from fixtures import *
from check_files import check

expected = base / "06_expected_results"
financial = [
    dict(
        case=1,
        baseline=1000,
        actual=1500,
        price=100,
        realized=90,
        cost=60,
        fixed=2000,
        net=135000,
        revenue=35000,
        units=500,
        uplift=0.5,
        baseContribution=40000,
        actualContribution=45000,
        concession=15000,
        spend=17000,
        profit=3000,
        roi=3 / 17,
        required=1400,
        requiredUplift=0.4,
    ),
    dict(
        case=2,
        baseline=1000,
        actual=1300,
        price=100,
        realized=85,
        cost=60,
        fixed=2000,
        net=110500,
        revenue=10500,
        units=300,
        uplift=0.3,
        baseContribution=40000,
        actualContribution=32500,
        concession=19500,
        spend=21500,
        profit=-9500,
        roi=-19 / 43,
        required=1680,
        requiredUplift=0.68,
    ),
    dict(
        case=3,
        relatedBase=800,
        relatedActual=650,
        displaced=150,
        displacementRate=0.3,
        cannibalisation=4500,
        profit=-1500,
    ),
    dict(case=4, expectedPost=1000, post=800, forward=200, dip=5000, profit=2500),
]
errors = dict(
    missing_required_columns="missing units",
    duplicate_transactions="duplicate ID",
    negative_sales="invalid units",
    invalid_dates="invalid date",
    invalid_sku_references="invalid sku reference",
    invalid_campaign_periods="invalid campaign period",
    missing_prices="missing price",
    inconsistent_financial_values="inconsistent financial values",
    invalid_discount_percentage="invalid percentage",
    empty_dataset="empty dataset",
    incorrectly_formatted_currency="unsupported currency",
    duplicate_outlet_ids="duplicate ID",
)
for k, x in dict(
    financial=financial,
    optimization=dict(
        budget=100000,
        capacities=[40000, 50000, 50000],
        rates=[0.5, 0.3, 0.2],
        allocation=[40000, 50000, 10000],
        profit=37000,
        roi=0.37,
    ),
    statistical=dict(
        control=[1, 2, 3, 4, 5],
        treatment=[3, 4, 5, 6, 7],
        difference=2,
        t=2,
        df=8,
        p=0.08051624,
        significant=False,
        confidence=0.95,
        interval=[-0.306004, 4.306004],
    ),
    validation=errors,
).items():
    (
        expected
        / ("expected_" + k + ("_errors" if k == "validation" else "_results") + ".json")
    ).write_text(json.dumps(x, indent=2))
book(expected / "expected_financial_results.xlsx", {"Cases": pd.DataFrame(financial)})
(expected / "manual_calculation_examples.md").write_text("""# Independent arithmetic

1. 1,500 × 90 = 135,000 net. Subtract 90,000 product cost, 40,000 baseline contribution and 2,000 fixed to get 3,000. ROI = 3,000 / 17,000. Break-even = 42,000 / 30.
2. 1,300 × 85 = 110,500. Subtract 78,000, 40,000 and 2,000 to get −9,500. Return = −9,500 / 21,500. Break-even = 42,000 / 25.
3. 150 displaced / 500 incremental = 30%. Subtract 150 × 30 from 3,000.
4. 1,500 × (97 − 75) − 25,000 − 500 = 7,500. Subtract 200 × 25 to get 2,500.
5. Linear divisible funding goes to the best slope until its cap binds. 40,000 × .5 + 50,000 × .3 + 10,000 × .2 = 37,000.
6. Two equal samples of five have variance 2.5 each. The standard error is 1, so t = 2 on 8 degrees of freedom. The two-sided Student table gives p ≈ .0805 and a critical value of 2.306.
""")
rows = []
for p in sorted(base.glob("*/*")):
    j = int(p.parent.name[:2])
    topic = p.stem.replace("_", " ")
    purpose = [
        "",
        "Map columns",
        "Load matched panels",
        "Validate commercial case",
        "Exercise rejection",
        "Check boundary handling",
        "Independent reference",
        "Scale validation",
        "Check native output",
    ][j]
    result = [
        "",
        "Accept template",
        "Accept panel",
        "Calculate results",
        "Reject",
        "Accept, check unavailable metrics",
        "Compare against tests",
        "Load pair together",
        "Open report",
    ][j]
    status = "Reference"
    module = "Data Workspace"
    if j == 3:
        i = int(p.name[:2])
        module = [
            "Performance",
            "Performance",
            "Pricing",
            "Demand",
            "Pricing",
            "Incentives",
            "Channels",
            "Spend",
            "Performance",
            "Experiments",
            "Experiments",
            "Optimizer",
            "Optimizer",
            "Optimizer",
            "Optimizer",
            "Optimizer",
            "Spend",
        ][i - 1]
        result = [
            "Profit 3000",
            "Profit -9500",
            "Loss 4500",
            "Dip 5000",
            "Negative coefficient",
            "Compare feasible rates",
            "Compare channel ROI",
            "Positive variance",
            "1400 units",
            "Welch significant",
            "Welch inconclusive",
            "Falling marginal response",
            "Budget respected",
            "Eligible launches only",
            "Bounded audience",
            "Bounded stock",
            "Separate outlet cohorts",
        ][i - 1]
    if j == 4:
        result = errors[p.stem]
    if j <= 5:
        found = check([p])
        assert not found if j != 4 else any(result in x for x in found), (p, found)
        status = "Rejected as expected" if found else "Accepted"
    if j == 8:
        module = "Reports"
    rows.append(
        {
            "File name": p.name,
            "Folder location": p.parent.name,
            "File format": p.suffix[1:],
            "Dataset size (bytes)": p.stat().st_size,
            "Business scenario": topic,
            "Purpose": purpose,
            "Expected behaviour": "Reject" if j == 4 else "Read",
            "Expected result": result,
            "Application module": module,
            "Validation status": status,
        }
    )
book(base / "TEST_FILE_INDEX.xlsx", {"File index": pd.DataFrame(rows)})
