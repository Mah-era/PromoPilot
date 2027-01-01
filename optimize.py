from engine import *
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix

dimensions = "campaign method brand category sku division district channel".split()
metrics = "spend units revenue contribution profit cannibalisation dip households adoption clearance".split()


def solve(values, A, lo, hi, cap, integer):
    return milp(
        -np.array(values),
        integrality=integer,
        bounds=Bounds(0, cap),
        constraints=LinearConstraint(A, lo, hi),
        options={"time_limit": 8, "mip_rel_gap": 0.0001},
    )


def plan(f, c):
    budget = float(c.get("budget", 1e7))
    obj = c.get("objective", "profit")
    if obj not in ("profit", "units", "households", "adoption", "clearance"):
        raise ValueError("Choose a supported objective")
    if budget < 0 or not np.isfinite(budget):
        raise ValueError("Check budget")
    a = f.copy()
    effective = (
        a.discount.where(a.method != methods[1], c["discount"] / 100)
        if "discount" in c
        else a.discount
    )
    a = a[effective <= c.get("maxDepth", 100) / 100].copy()
    if c.get("exclude"):
        a = a[~a.campaign.isin(c["exclude"])]
    a = (
        a[(a.spend > 0) & (a.baseline > 0)]
        .sort_values("start")
        .tail(300)
        .reset_index(drop=True)
    )
    if not len(a):
        return dict(
            status="Infeasible",
            reason="No eligible campaigns with observed investment and baseline.",
        )
    n = len(a)
    size = n * 4
    if c.get("manualOnly"):
        c = c.copy()
        c["limits"] = [
            *c.get("limits", []),
            *[
                dict(key="method", value=m, min=budget * w / 100, max=budget * w / 100)
                for m, w in c["manual"].items()
            ],
        ]
        c["full"] = True
    activation = (
        np.minimum(a.fixed * 0.2, a.spend * 0.12) * c.get("activation", 100) / 100
    )
    duration = c.get("duration", 0) or a.duration
    cap = a.spend * 1.5 * duration / a.duration
    discount = c.get("discount", None)
    rate = c.get("rate", None)
    multiplier = c.get("response", 100) / 100
    extra = 0
    if discount is not None:
        delta = (discount / 100 - a.discount) * (a.method == methods[1])
        multiplier = multiplier * np.exp(3 * delta)
        extra = delta * a.price * a.actual
    if rate is not None:
        delta = (rate / 100 - a.rate) * (a.method == methods[0])
        multiplier = multiplier * np.exp(5 * delta)
        extra = extra + delta * a.price * a.actual
    cap = np.maximum(activation + 1, cap + extra * 1.5)
    potential = a.units.clip(lower=0) * multiplier * (duration / a.duration) ** 0.65
    lost = a.displaced * c.get("substitution", 100) / 100
    post = a.forward * c.get("postLoss", 100) / 100
    net = (potential - lost - post).clip(lower=0)
    cost = a.cost * c.get("cost", 100) / 100

    # Tranches span 50%, 100% and 150% of observed variable funding.
    def stack(*x):
        return np.column_stack(x).ravel()

    def curve(v):
        return stack(v * 0, v * 0.62, v * 0.38, v * 0.18)

    spend = stack(activation, *[(cap - activation) / 3] * 3)
    zero = spend * 0
    units = curve(net)
    con = curve(potential * (a.price - cost))
    cann = curve(lost * a.otherMargin)
    dip = curve(post * (a.price - cost))
    # Keep price concessions inside the funding envelope at each spend level.
    priceShare = (
        a.concession
        + (
            (discount / 100 - a.discount)
            * (a.method == methods[1])
            * a.price
            * a.actual
            if discount is not None
            else 0
        )
    ).clip(lower=0)
    priceShare = (priceShare * 1.5 / (cap - activation)).clip(0, 1)
    priceCut = (
        spend * np.repeat(priceShare.to_numpy(), 4) * (1 - np.tile([1, 0, 0, 0], n))
    )
    reach = np.minimum(
        net
        * a.channel.map(
            {
                "General Trade": 0.35,
                "Modern Trade": 0.29,
                "Wholesale": 0.12,
                "E-commerce": 0.48,
                "Convenience Stores": 0.4,
            }
        ),
        a.population / 1.18,
    )
    vals = dict(
        spend=spend,
        units=units,
        revenue=curve(potential * a.price) - priceCut,
        contribution=con - priceCut,
        profit=con - spend - cann - dip,
        cannibalisation=cann,
        dip=dip,
        households=curve(reach),
        adoption=curve(reach * a.new * 0.6),
        clearance=curve(np.minimum(net, a.stock / 1.18)),
    )
    rows = []
    bounds = []
    names = []

    def add(v, l, h, name):
        if l > h:
            raise ValueError("Contradictory bounds for " + name)
        rows.append(v)
        bounds.append((l, h))
        names.append(name)

    inf = np.inf
    add(spend, budget if c.get("full") else 0, budget, "Budget")
    for rule in c.get("limits", []):
        key = rule["key"]
        v = rule["value"]
        if key not in dimensions:
            raise ValueError("Invalid constraint dimension")
        add(
            spend * np.repeat(a[key].eq(v).to_numpy(), 4),
            rule.get("min", 0),
            rule.get("max", inf),
            key + " · " + v,
        )
    if "roi" in c:
        add(vals["profit"] - spend * c["roi"] / 100, 0, inf, "ROI floor")
    if "margin" in c:
        add(
            vals["contribution"] - vals["revenue"] * c["margin"] / 100,
            0,
            inf,
            "Contribution margin",
        )
    on = np.tile([1, 0, 0, 0], n)
    if "retailers" in c:
        add(
            on * np.repeat(a.retailers.to_numpy(), 4), 0, c["retailers"], "Retailer cap"
        )
    for idx in a.groupby(["district", "channel"]).indices.values():
        if len(idx) > 1:
            add(
                on * np.repeat(np.isin(np.arange(n), idx), 4),
                0,
                1,
                "Audience exclusivity",
            )
    for group in c.get("exclusive", []):
        add(
            on * np.repeat(a.campaign.isin(group).to_numpy(), 4),
            0,
            1,
            "Exclusive options",
        )
    A = lil_matrix((len(rows) + 5 * n, size))
    A[: len(rows)] = np.array(rows)
    for i in range(n):
        j = 4 * i
        k = len(rows) + 5 * i
        minimum = max(c.get("minimum", 0), activation[i] + 1)
        A[k : k + 5, j : j + 4] = [
            [-1, 1, 0, 0],
            [0, -1, 1, 0],
            [0, 0, -1, 1],
            [activation[i] - minimum, *spend[j + 1 : j + 4]],
            [0, *curve(potential.iloc[i : i + 1])[1:]],
        ]
        bounds.extend(
            [(-inf, 0)] * 3
            + [(0, inf), (0, a.available[i] if c.get("availability", True) else inf)]
        )
    A = A.tocsr()
    lo, hi = np.array(bounds).T
    # Monotone segments form a concave envelope. Use binary transitions
    # when a lower bound could reward a non-physical mix of partial tranches.
    if (
        c.get("full")
        or c.get("limits")
        or c.get("minimum")
        or "margin" in c
        or "roi" in c
    ):
        from scipy.sparse import hstack, vstack, csr_matrix

        extraRows = lil_matrix((4 * n, size + 2 * n))
        for i in range(n):
            for h in range(2):
                j = 4 * i + h + 1
                k = 4 * i + 2 * h
                extraRows[k, j] = -1
                extraRows[k, size + 2 * i + h] = 1
                extraRows[k + 1, j + 1] = 1
                extraRows[k + 1, size + 2 * i + h] = -1
        optA = vstack([hstack([A, csr_matrix((len(lo), 2 * n))]), extraRows]).tocsr()
        res = solve(
            np.r_[vals[obj], np.zeros(2 * n)],
            optA,
            np.r_[lo, np.full(4 * n, -inf)],
            np.r_[hi, np.zeros(4 * n)],
            1,
            np.r_[on, np.ones(2 * n)],
        )
        if res.x is not None:
            res.x = res.x[:size]
    else:
        res = solve(vals[obj], A, lo, hi, 1, on)
    if res.x is None:
        return dict(
            status={2: "Infeasible", 1: "Time limit reached"}.get(res.status, "Failed"),
            reason="Check "
            + ", ".join(dict.fromkeys(names))
            + " against eligible capacity and activation minimums. "
            + res.message,
        )

    def evaluate(x, name):
        y = A @ x
        out = {k: float(v @ x) for k, v in vals.items()}
        out.update(
            strategy=name,
            roi=ratio(out["profit"], out["spend"]),
            feasible=bool(
                np.all((y >= lo - 0.01) & (y <= hi + 0.01))
                and max(x) <= 1.00001
                and min(x) >= -0.00001
            ),
            unallocated=max(0, budget - out["spend"]),
        )
        return out

    # Eliminate zero-benefit activations if all constraints remain satisfied.
    for i in range(n):
        sl = slice(4 * i, 4 * i + 4)
        if res.x[4 * i] > 0.5 and vals[obj][sl] @ res.x[sl] <= 1e-8:
            candidate = res.x.copy()
            candidate[sl] = 0
            y = A @ candidate
            if np.all((y >= lo - 0.0001) & (y <= hi + 0.0001)):
                res.x = candidate
    result = evaluate(res.x, "Optimized")
    alloc = a[dimensions].copy()
    alloc["duration"] = duration
    for k, v in vals.items():
        alloc[k] = (v * res.x).reshape(n, 4).sum(1)
    alloc["roi"] = ratio(alloc.profit, alloc.spend)
    alloc["marginal"] = vals["profit"].reshape(n, 4)[:, 1] / ((cap - activation) / 3)
    alloc["lastMarginal"] = vals["profit"].reshape(n, 4)[:, 3] / (
        (cap - activation) / 3
    )
    alloc["rejected"] = np.where(
        alloc.spend > 0.01,
        "Funded",
        np.where(
            alloc.marginal < 0, "Negative initial return", "Other options or limits"
        ),
    )
    compare = []
    for name in ["Historical", "Equal", "Manual"]:
        weights = (
            a.spend / a.spend.sum()
            if name == "Historical"
            else a.method.map(
                {
                    m: (
                        1 / a.method.nunique()
                        if name == "Equal"
                        else c.get("manual", {}).get(m, 20) / 100
                    )
                    for m in methods
                }
            )
            / a.groupby("method").campaign.transform("count")
        )
        # Keep the largest past placement in each audience, then fund
        # those representatives proportionally within each mechanism.
        target = (weights * budget).groupby(a.method).sum()
        representatives = a.groupby(["district", "channel"]).spend.idxmax()
        pay = pd.Series(0.0, index=a.index)
        for method, g in a.loc[representatives].groupby("method"):
            eligible = g.index
            while len(eligible):
                part = target[method] * a.spend[eligible] / a.spend[eligible].sum()
                slack = part - np.maximum(c.get("minimum", 0), activation[eligible] + 1)
                if slack.min() >= 0:
                    pay.loc[eligible] = part
                    break
                eligible = eligible.drop(slack.idxmin())
        t = (pay - activation) / ((cap - activation) / 3)
        x = stack((pay > 0) * 1, t.clip(0, 1), (t - 1).clip(0, 1), (t - 2).clip(0, 1))
        v = evaluate(x, name)
        if abs(v["spend"] - budget) > 0.01:
            v["feasible"] = False
        v["improvement"] = result[obj] - v[obj]
        v["profitDelta"] = result["profit"] - v["profit"]
        compare.append(v)
        alloc[name] = (spend * x).reshape(n, 4).sum(1)
    y = A @ res.x
    binding = sorted(
        set(
            names[i]
            for i in range(len(names))
            if min(hi[i] - y[i], y[i] - lo[i]) < 0.01
        )
    )
    sensitivity = []
    for r in np.arange(0, 1.61, 0.1):
        sensitivity.append(
            dict(
                responsePct=r * 100,
                profit=(
                    result["profit"]
                    + result["spend"]
                    + result["dip"]
                    + result["cannibalisation"]
                )
                * r
                - result["spend"]
                - result["dip"]
                - result["cannibalisation"],
            )
        )
    return dict(
        status="Optimal" if res.success else "Feasible · time limit",
        gap=res.mip_gap,
        objective=obj,
        result=result,
        allocation=alloc.to_dict("records"),
        comparison=compare + [result],
        binding=binding,
        active=list(dict.fromkeys(names)),
        sensitivity=sensitivity,
        breakResponse=ratio(
            result["spend"] + result["dip"] + result["cannibalisation"],
            result["profit"]
            + result["spend"]
            + result["dip"]
            + result["cannibalisation"],
        ),
    )
