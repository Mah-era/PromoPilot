from engine import *
import statsmodels.api as sm
from statsmodels.stats.power import TTestIndPower, TTestPower
from statsmodels.stats.proportion import (
    proportions_ztest,
    confint_proportions_2indep,
    proportion_effectsize,
)
from scipy import stats
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.inspection import permutation_importance


def scores(y, p):
    e = p - y
    return dict(
        mae=np.abs(e).mean(),
        rmse=np.sqrt((e**2).mean()),
        bias=e.mean(),
        wape=ratio(np.abs(e).sum(), np.abs(y).sum()),
    )


def features(f):
    return pd.get_dummies(
        f[
            [
                "discount",
                "duration",
                "rate",
                "method",
                "channel",
                "category",
                "brand",
                "planned",
                "price",
                "season",
            ]
        ],
        dtype=float,
    )


@lru_cache(6)
def fit(path, benchmark):
    f = frame(path, 14, benchmark).dropna(subset=["uplift"]).sort_values("start").copy()
    f["season"] = f.month.str[-2:]
    months = f.month.unique()
    if len(months) < 10 or len(f) < 80:
        return None
    cut = months[int(len(months) * 0.8)]
    train = f.month < cut
    x = features(f[train])
    y = f.uplift
    models = {
        "Ridge": make_pipeline(StandardScaler(), Ridge(alpha=40)),
        "Forest": RandomForestRegressor(
            n_estimators=80, random_state=17, min_samples_leaf=7
        ),
    }
    errors = {}
    folds = []
    for name, model in models.items():
        res = []
        for frac in [0.4, 0.6]:
            lo = months[int(len(months) * frac)]
            hi = months[int(len(months) * (frac + 0.2))]
            a = f.month < lo
            b = (f.month >= lo) & (f.month < hi)
            model.fit(x.loc[f.index[a]], y[a])
            res.extend(y[b] - model.predict(x.loc[f.index[b]]))
        errors[name] = np.array(res)
    best = min(errors, key=lambda k: np.mean(np.abs(errors[k])))
    test = features(f[~train]).reindex(columns=x.columns, fill_value=0)
    results = []
    for name, m in models.items():
        m.fit(x, y[train])
        results.append(
            dict(
                model=name,
                validation=np.abs(errors[name]).mean(),
                **scores(y[~train], m.predict(test)),
            )
        )
    results.append(dict(model="Training mean", **scores(y[~train], y[train].mean())))
    model = models[best]
    imp = permutation_importance(
        model, test, y[~train], scoring="neg_mean_absolute_error", random_state=3
    )
    drivers = list(test.columns[np.argsort(-imp.importances_mean)[:5]])
    return (
        model,
        x.columns,
        dict(
            model=best,
            drivers=drivers,
            training=f.month.min() + " – " + months[int(len(months) * 0.8) - 1],
            test=cut + " – " + f.month.max(),
            metrics=results,
            radius=np.quantile(abs(errors[best]), 0.9, method="higher"),
        ),
    )


def forecast(path, f, c):
    trained = fit(path, c.get("benchmark", False))
    if not trained:
        return dict(warning="Training requires 80 campaigns and ten months.")
    m, cols, info = trained
    a = f.copy()
    a["duration"] = c["days"]
    a["discount"] = c["depth"] / 100
    out = []
    for h in range(1, c["horizon"] + 1):
        date = pd.Timestamp(max(frame(path).month) + "-01") + pd.DateOffset(months=h)
        a["season"] = date.strftime("%m")
        pred = np.maximum(
            -1, m.predict(features(a).reindex(columns=cols, fill_value=0))
        )
        b = f.baseline / f.duration * c["days"] * (1.004**h)
        q = b * (1 + pred)
        actual = q * f.price * (1 - a.discount)
        out.append(
            dict(
                month=date.strftime("%Y-%m"),
                baseline=b.sum(),
                actual=q.sum(),
                low=np.maximum(0, q - b * info["radius"]).sum(),
                high=(q + b * info["radius"]).sum(),
                uplift=ratio(q.sum() - b.sum(), b.sum()),
                net=actual.sum(),
                profit=(
                    actual
                    - q * (f.cost + f.variable)
                    - b * (f.price - f.cost)
                    - f.fixed
                    - f.cannibalisation
                    - f.dip
                ).sum(),
            )
        )
    return dict(**info, projection=out)


def arc(q0, q1, p0, p1):
    if min(p0, p1, q0, q1) <= 0 or p1 == p0:
        return None
    return (q1 - q0) / (q0 + q1) * (p1 + p0) / (p1 - p0)


def elasticity(f):
    z = f[(f.baseline > 0) & (f.actual > 0) & (f.realized > 0)].copy()
    z["lp"] = np.log(z.realized / z.price)
    if len(z) < 15 or z.lp.nunique() < 3:
        return dict(warning="Need at least 15 campaigns and three relative prices.")
    x = sm.add_constant(
        pd.get_dummies(
            z[["lp", "method", "month", "channel", "rate"]].assign(
                month=z.month.str[-2:]
            ),
            drop_first=True,
            dtype=float,
        )
    )
    if len(z) - np.linalg.matrix_rank(x) < 6 or np.linalg.matrix_rank(
        x
    ) == np.linalg.matrix_rank(x.drop(columns="lp")):
        return dict(warning="Insufficient independent price variation.")
    m = sm.OLS(np.log(z.actual / z.baseline), x).fit(cov_type="HC3")
    return dict(beta=m.params.lp, interval=m.conf_int().loc["lp"].tolist(), n=len(z))


def experiment(e, kind="Welch", confidence=95, effect=0.5, multiple=1):
    paired = kind == "Paired"
    binary = kind == "Trial"
    col = "trial" if binary else "post"
    a = e[e.arm == "Treatment"][col].to_numpy(float)
    b = e[e.arm == ("Treatment" if paired else "Control")][
        "pre" if paired else col
    ].to_numpy(float)
    if (
        min(len(a), len(b)) < 2
        or (
            np.var(a - b)
            if paired
            else np.var(np.r_[a, b])
            if binary
            else np.var(a) + np.var(b)
        )
        == 0
    ):
        return dict(warning="Insufficient outlets or zero variance.")
    alpha = (1 - confidence / 100) / multiple
    if binary:
        _, p = proportions_ztest([a.sum(), b.sum()], [len(a), len(b)])
        ci = confint_proportions_2indep(
            a.sum(), len(a), b.sum(), len(b), method="newcomb", alpha=alpha
        )
        d = proportion_effectsize(a.mean(), b.mean())
    else:
        test = (
            stats.ttest_rel(a, b) if paired else stats.ttest_ind(a, b, equal_var=False)
        )
        ci = test.confidence_interval(1 - alpha)
        p = test.pvalue
        d = (a.mean() - b.mean()) / (
            np.std(a - b, ddof=1)
            if paired
            else np.sqrt(
                ((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1))
                / (len(a) + len(b) - 2)
            )
        )
    power = TTestPower() if paired else TTestIndPower()
    return dict(
        treatment=a.tolist(),
        control=b.tolist(),
        difference=a.mean() - b.mean(),
        relative=ratio(a.mean() - b.mean(), b.mean()),
        p=p,
        interval=list(ci),
        effect=d,
        significant=bool(p < alpha),
        power=power.power(effect, len(a), alpha),
        requiredN=np.ceil(power.solve_power(effect, power=0.8, alpha=alpha)),
        mde=power.solve_power(nobs=len(a), power=0.8, alpha=alpha)
        if paired
        else power.solve_power(nobs1=len(a), power=0.8, alpha=alpha),
    )


def incentives(f, c):
    price = np.average(f.price, weights=f.baseline + 1)
    margin = np.average(f.price - f.cost, weights=f.baseline + 1)
    base = (f.baseline / f.duration / f.retailers).mean() * c["days"]
    out = []
    for rate in sorted(set([*np.arange(0, 20.1, 0.25), c["rate"]])):
        interest = 1 - np.exp(-0.23 * (rate + c["fixed"] / max(1, base * price) * 100))
        q = base * (1 + 0.48 * interest)
        n = c["shops"] * interest * min(1, q / max(1, c["threshold"]))
        inc = n * (q - base)
        pay = c["fixed"] * n + rate / 100 * price * (inc if c["incremental"] else n * q)
        out.append(
            dict(
                ratePct=rate,
                participants=n,
                units=inc,
                revenue=inc * price,
                payout=pay,
                contribution=inc * margin,
                profit=inc * margin - pay,
                roi=ratio(inc * margin - pay, pay),
            )
        )
    return dict(
        curve=out,
        best=max(
            (x for x in out if x["payout"] <= c["budget"]),
            key=lambda x: x["profit"],
            default=None,
        ),
    )
