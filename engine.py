from generate import *
from finance import *
from functools import lru_cache


def load(path):
    return {f.stem: pd.read_parquet(f) for f in Path(path).glob("*.parquet")}


def panel(t):
    o = t["outlets"].merge(t["geography"])
    p = t["promotions"].merge(t["products"], on="sku").set_index("campaign")
    p["postedVariable"] = (
        t["trade_spend"]
        .query("kind=='Variable'")
        .groupby("campaign")
        .amount.sum()
        .reindex(p.index, fill_value=0)
    )
    p["retailers"] = o[o.arm == "Treatment"].groupby("campaign").size()
    p = p.join(o.groupby("campaign")[["division", "district", "channel"]].first())
    p["duration"] = (pd.to_datetime(p.end) - pd.to_datetime(p.start)).dt.days + 1
    p["month"] = p.start.str[:7]
    s = t["sales"].merge(o[["outlet", "campaign", "arm"]], on="outlet")
    s["day"] = (s.date - pd.to_datetime(s.campaign.map(p.start))).dt.days
    s["other"] = s.sku != s.campaign.map(p.sku)
    s["cogs"] = s.cost * s.units
    daily = (
        s.groupby(["campaign", "arm", "other", "day"])[
            ["units", "gross", "net", "cogs"]
        ]
        .sum()
        .reset_index()
    )
    daily["duration"] = daily.campaign.map(p.duration)
    daily["period"] = np.select(
        [daily.day < 0, daily.day < daily.duration], ["pre", "live"], "post"
    )
    return p, daily


def evaluate(p, d, window=14, benchmark=False, weight=1):
    f = p.copy()
    g = d[d.day < d.duration + window].groupby(["campaign", "arm", "other", "period"])
    u = g.units.sum().unstack(["arm", "other", "period"])

    def get(arm, other, time):
        return (
            u.get((arm, other, time), pd.Series(0, index=f.index))
            .reindex(f.index)
            .fillna(0)
        )

    def expected(other, time):
        pre = get("Treatment", other, "pre")
        t = get("Control", other, time)
        c = get("Control", other, "pre")
        days = g.size().unstack(["arm", "other", "period"])
        simple = (
            pre
            * days.get(("Treatment", other, time), 0)
            / days.get(("Treatment", other, "pre"), 1)
        )
        return (
            simple.fillna(0)
            if benchmark
            else (pre * ratio(t, c)).fillna(simple).fillna(0)
        )

    f["pre"] = get("Treatment", False, "pre")
    f["baseline"] = expected(False, "live")
    f["actual"] = get("Treatment", False, "live")
    f["post"] = get("Treatment", False, "post")
    f["expectedPost"] = expected(False, "post")
    f["observedDays"] = (
        g.size()
        .unstack(["arm", "other", "period"])
        .get(("Treatment", False, "post"), 0)
    )
    f["benchmarkUnits"] = (
        f.pre
        * f.duration
        / g.size()
        .unstack(["arm", "other", "period"])
        .get(("Treatment", False, "pre"), 1)
    )
    f["gain"] = (f.post - f.expectedPost).clip(lower=0)
    f["forward"] = (f.expectedPost - f.post).clip(lower=0) * weight
    f["relatedBase"] = expected(True, "live")
    f["relatedActual"] = get("Treatment", True, "live")
    f["displaced"] = np.minimum(
        (f.relatedBase - f.relatedActual).clip(lower=0) * weight,
        (f.actual - f.baseline).clip(lower=0),
    )
    f["uncertainty"] = (
        1.96
        * f.baseline
        * np.sqrt(
            sum(
                1 / x.replace(0, np.nan)
                for x in [
                    f.pre,
                    get("Control", False, "live"),
                    get("Control", False, "pre"),
                ]
            )
        )
    )
    a = (
        d[(d.arm == "Treatment") & (d.period == "live")]
        .groupby(["campaign", "other"])[["gross", "net", "cogs", "units"]]
        .sum()
    )
    b = a.xs(False, level=1)
    f = f.join(b[["gross", "net", "cogs"]])
    f["realized"] = ratio(f.net, f.actual).fillna(f.price * (1 - f.discount))
    f["unitCost"] = ratio(f.cogs, f.actual).fillna(f.cost)
    f["otherMargin"] = ratio(a.net - a.cogs, a.units).unstack().get(True, 0)
    f["otherMargin"] = f.otherMargin.fillna(0)
    return financial(f).reset_index()


@lru_cache(3)
def dataset(path):
    t = load(path)
    p, d = (
        panel(t)
        if len(t.get("promotions", [])) and len(t) >= 7
        else (pd.DataFrame(), None)
    )
    return {k: v for k, v in t.items() if k != "sales"}, p, d, len(t.get("sales", []))


@lru_cache(10)
def frame(path, window=14, benchmark=False, weight=1):
    _, p, d, _ = dataset(path)
    return evaluate(p, d, window, benchmark, weight) if len(p) else p
