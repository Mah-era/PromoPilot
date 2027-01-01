import pytest, itertools
from fixtures import fixture
from models import *
from optimize import plan, solve
from imports import validate
from finance import *


@pytest.mark.parametrize(
    "i,profit,rev,roi,be,required,con",
    [
        (1, 3000, 35000, 3 / 17, 1400, 0.4, 45000),
        (2, -9500, 10500, -95 / 215, 1680, 0.68, 32500),
    ],
)
def test_money(i, profit, rev, roi, be, required, con):
    f = evaluate(*panel(fixture(i)))
    x = f.iloc[0]
    assert (
        x.baseRevenue,
        x.revenue,
        x.baseContribution,
        x.actualContribution,
        x.profit,
        x.required,
    ) == (100000, rev, 40000, con, profit, be)
    assert x.roi == pytest.approx(roi) and x.requiredUplift == pytest.approx(required)
    assert x.expenses == 2000 and x.variance == x.spend - 18000
    assert x.actual * x.realized == x.net


def test_external():
    x = evaluate(*panel(fixture(3))).iloc[0]
    assert (x.displacementRate, x.cannibalisation, x.profit) == (0.3, 4500, -1500)
    y = evaluate(*panel(fixture(4))).iloc[0]
    assert (y.forward, y.dip, y.profit) == (200, 5000, 2500)


def test_portfolio():
    f = pd.concat([evaluate(*panel(fixture(i))) for i in [1, 2]], ignore_index=True)
    assert aggregate(f).roi[0] == pytest.approx(-6500 / 38500)
    assert ratio(10, 0) is None
    for i, k in [(21, "uplift"), (22, "roi"), (23, "required")]:
        assert pd.isna(evaluate(*panel(fixture(i)))[k].iloc[0])


def test_double_entry():
    t = fixture(1)
    t["trade_spend"] = pd.concat([t["trade_spend"]] * 2)
    assert validate(t)[0]


def test_linear():
    x = solve([0.5, 0.3, 0.2], [[1, 1, 1]], [0], [100000], [40000, 50000, 50000], 0)
    assert list(x.x) == [40000, 50000, 10000] and -x.fun == 37000


def test_binary_enumeration():
    v = [4, 5, -1]
    w = [3, 4, 1]
    x = solve(v, [w], [0], [5], 1, 1)
    assert (
        -x.fun
        == max(
            np.dot(v, a)
            for a in itertools.product(range(2), repeat=3)
            if np.dot(a, w) <= 5
        )
        == 5
    )


def test_limits():
    f = evaluate(*panel(fixture(1)))
    assert plan(f, {"budget": 0})["result"]["spend"] == 0
    assert plan(f, {"budget": 200})["result"]["spend"] == 0
    assert (
        plan(f, {"budget": 100, "minimum": 500, "full": True})["status"] == "Infeasible"
    )
    assert plan(f, {"budget": 5000, "roi": 1000})["result"]["spend"] == 0
    p = plan(f, {"limits": [dict(key="brand", value="Velora", min=3000, max=3000)]})
    assert p["result"]["spend"] == pytest.approx(3000)
    profits = [
        plan(f, {"full": True, "budget": x})["result"]["profit"]
        for x in [5000, 13000, 21000]
    ]
    assert profits[1] - profits[0] > profits[2] - profits[1]
    assert (
        plan(f, {"activation": 200, "full": True, "budget": 5000})["result"]["profit"]
        < profits[0]
    )
    with pytest.raises(ValueError):
        plan(f, {"limits": [dict(key="brand", value="Velora", min=10, max=1)]})


def test_stats():
    e = pd.DataFrame(
        dict(
            arm=["Control"] * 5 + ["Treatment"] * 5, post=[1, 2, 3, 4, 5, 3, 4, 5, 6, 7]
        )
    )
    r = experiment(e)
    assert r["p"] == pytest.approx(0.08051624, abs=0.000001)
    assert r["interval"] == pytest.approx([-0.306004, 4.306004], abs=0.00001)
    assert (
        r["effect"] == pytest.approx(2 / np.sqrt(2.5))
        and r["power"] < 0.2
        and r["requiredN"] == 64
    )
    assert "warning" in experiment(e.head(6)) and "warning" in experiment(
        e.assign(post=1)
    )
    e.loc[5:, "post"] += 10
    assert experiment(e)["significant"]


def test_forecast():
    path = str(root)
    _, cols, info = fit(path, False)
    assert not set(
        ["actual", "profit", "units", "uplift", "spend", "net", "post"]
    ) & set(cols)
    assert info["training"].split()[-1] < info["test"].split()[0]
    assert scores(np.array([1, 3]), np.array([2, 2])) == dict(
        mae=1, rmse=1, bias=0, wape=0.5
    )
    f = frame(path)
    p = forecast(path, f, dict(days=10, depth=10, horizon=2))
    assert all(x["low"] <= x["actual"] <= x["high"] for x in p["projection"])
    assert np.isclose(arc(100, 80, 10, 12), -11 / 9)
    assert "warning" in elasticity(f.head(5))
    assert elasticity(f)["beta"] < 0


def test_incentive():
    c = dict(
        rate=3,
        days=10,
        shops=100,
        threshold=0,
        fixed=0,
        budget=1000000,
        incremental=True,
    )
    r = incentives(frame(str(root)), c)
    assert r["curve"][0]["payout"] == 0 and r["best"]["payout"] <= c["budget"]
    assert r["best"]["profit"] == max(
        x["profit"] for x in r["curve"] if x["payout"] <= c["budget"]
    )


def test_scale():
    t, p, d, n = dataset(str(root))
    assert n == 1290600 and len(p) == 720
    assert (
        p.brand.nunique() == 15
        and p.sku.nunique() == 150
        and p.district.nunique() == 64
    )
    assert frame(str(root)).spend.sum() == pytest.approx(
        t["trade_spend"].amount.sum(), abs=0.0001
    )
    assert len(generate(n=1)["sales"]) == len(generate(n=1)["sales"])


@pytest.mark.parametrize(
    "objective", ["profit", "units", "households", "adoption", "clearance"]
)
def test_all_objectives(objective):
    f = frame(str(root), 14, False, 0.5)
    result = plan(f[f.start > "2026"], {"objective": objective})
    assert result["status"] == "Optimal"
    assert all(x["feasible"] for x in result["comparison"])
    assert result["result"]["spend"] <= 10000000.01
    assert all(
        x[objective] <= result["result"][objective] + 0.01 for x in result["comparison"]
    )
    a = pd.DataFrame(result["allocation"])
    assert a[a.spend > 0.01].groupby(["district", "channel"]).size().max() == 1
    assert a.clearance.le(
        f.set_index("campaign").stock.reindex(a.campaign).values + 0.01
    ).all()


def test_binary_and_paired():
    t = generate(n=1)
    e = t["experiments"].merge(t["outlets"][["outlet", "arm"]])
    assert len(experiment(e, "Paired")["treatment"]) == 10
    e["trial"] = np.where(e.arm == "Control", 0, 1)
    assert experiment(e, "Trial")["significant"]


def test_deterministic():
    for name, t in generate(n=2).items():
        pd.testing.assert_frame_equal(t, generate(n=2)[name])


def test_ledger_duplicate_transaction():
    t = fixture(1)
    s = t["sales"]
    t["sales"] = pd.concat([s, s.head(1)])
    assert any("duplicate daily" in msg for msg in validate(t)[0])


def test_rate_override():
    f = evaluate(*panel(fixture(1)))
    assert plan(f, dict(discount=20, maxDepth=10))["status"] == "Infeasible"
    assert plan(f, dict(retailers=0))["result"]["spend"] == 0


def test_payout_structures():
    c = dict(
        rate=3,
        days=10,
        shops=100,
        threshold=0,
        fixed=0,
        budget=1000000,
        incremental=True,
    )
    f = frame(str(root))
    a = incentives(f, c)["curve"][12]
    c["incremental"] = False
    assert a["payout"] == pytest.approx(0.03 * a["revenue"])
    assert a["payout"] < incentives(f, c)["curve"][12]["payout"]
