import numpy as np, pandas as pd


def ratio(x, y):
    return x / y.where(y > 0) if isinstance(y, pd.Series) else x / y if y > 0 else None


def financial(f):
    f = f.copy()
    f["units"] = f.actual - f.baseline
    f["uplift"] = ratio(f.units, f.baseline)
    f["baseRevenue"] = f.baseline * f.price
    f["revenue"] = f.net - f.baseRevenue
    f["concession"] = f.gross - f.net
    f["expenses"] = f.fixed + (
        f.postedVariable if "postedVariable" in f else f.actual * f.variable
    )
    f["spend"] = f.expenses + f.concession
    f["baseContribution"] = f.baseRevenue - f.baseline * f.cost
    f["actualContribution"] = f.net - f.cogs
    f["contribution"] = f.actualContribution - f.baseContribution
    f["cannibalisation"] = f.displaced * f.otherMargin
    f["dip"] = f.forward * (f.price - f.cost)
    f["profit"] = f.contribution - f.expenses - f.cannibalisation - f.dip
    f["roi"] = ratio(f.profit, f.spend)
    f["required"] = ratio(
        f.baseContribution + f.fixed + f.cannibalisation + f.dip,
        f.realized - f.unitCost - f.variable,
    )
    f["gap"] = f.required - f.baseline
    f["requiredUplift"] = ratio(f.gap, f.baseline)
    f["breakRevenue"] = f.required * f.realized
    f["safety"] = ratio(f.actual - f.required, f.actual)
    f["variance"] = f.spend - f.planned
    f["remaining"] = -f.variance
    for key, x, y in [
        ("utilization", f.spend, f.planned),
        ("margin", f.actualContribution, f.net),
        ("efficiency", f.revenue, f.spend),
        ("costPerUnit", f.spend, f.units),
        ("intensity", f.spend, f.net),
        ("displacementRate", f.displaced, f.units),
        ("sustained", f.units - f.forward - f.displaced, f.baseline),
    ]:
        f[key] = ratio(x, y)
    return f


sums = "planned spend actual baseline units gross net cogs baseRevenue revenue baseContribution actualContribution contribution concession expenses displaced cannibalisation forward dip profit pre post expectedPost gain".split()


def aggregate(f, key=None):
    a = f.assign(wins=(f.actual >= f.required).astype(int), count=1)
    a = (a.groupby(key) if key else a.groupby(lambda i: "All"))[
        sums + ["wins", "count"]
    ].sum()
    for k, x, y in [
        ("roi", "profit", "spend"),
        ("uplift", "units", "baseline"),
        ("utilization", "spend", "planned"),
        ("winRate", "wins", "count"),
        ("perCampaign", "profit", "count"),
    ]:
        a[k] = ratio(a[x], a[y])
    a["variance"] = a.spend - a.planned
    a["remaining"] = -a.variance
    return a.reset_index()
