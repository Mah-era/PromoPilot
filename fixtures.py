from generate import *
from imports import keys

base = Path("test_files")


def book(path, t):
    with pd.ExcelWriter(path, engine="xlsxwriter") as w:
        for k, f in t.items():
            f.to_excel(w, sheet_name=k, index=False)
            ws = w.sheets[k]
            ws.freeze_panes(1, 1)
            ws.set_column(0, len(f.columns) - 1, 23)
            ws.autofilter(0, 0, len(f), len(f.columns) - 1)


def fixture(i):
    t = generate(n=1, k=2)
    p = t["promotions"]
    s = t["sales"]
    o = t["outlets"]
    t["products"] = t["products"].iloc[:2].copy()
    t["geography"] = geo.iloc[:1].copy()
    t["products"]["price"] = [100, 100]
    t["products"]["cost"] = [60, 70]
    q = 1300 if i == 2 else 1500
    price = 85 if i == 2 else 90
    if i == 22:
        price = 100
    if i == 4:
        price = 97
        t["products"]["cost"] = [75, 70]
    p["end"] = p.start
    p["discount"] = (100 - price) / 100
    p["variable"] = 0
    p["fixed"] = 0 if i == 22 else 2000
    p["method"] = methods[1]
    p["rate"] = 0
    if i == 4:
        p["fixed"] = 500
    p["planned"] = 10000 if i == 8 else 18000
    s = s[s.date.between("2024-01-07", "2024-01-09")].copy()
    live = s.date.eq("2024-01-08") & s.outlet.isin(o[o.arm == "Treatment"].outlet)
    main = s.sku.eq("S001")
    s["units"] = np.where(main, 1000, 800)
    s.loc[live & main, "units"] = q
    if i == 3:
        s.loc[live & ~main, "units"] = 650
    if i == 4:
        s.loc[
            main
            & (s.date > "2024-01-08")
            & s.outlet.isin(o[o.arm == "Treatment"].outlet),
            "units",
        ] = 800
    if i == 21:
        s.loc[main & (s.date < "2024-01-08"), "units"] = 0
    if i == 23:
        t["products"]["cost"] = [105, 70]
    s["price"] = 100
    s["realized"] = np.where(live & main, price, 100)
    s["cost"] = np.where(main, t["products"].cost.iloc[0], 70)
    s["gross"] = s.units * 100
    s["net"] = s.units * s.realized
    s["exposure"] = np.where(live & main, "C0001", "")
    t["sales"] = s
    t["trade_spend"]["amount"] = [p.fixed.iloc[0], 0, (100 - price) * q]
    e = t["experiments"]
    e["pre"] = 0 if i == 21 else 1000
    e["post"] = np.where(e.outlet.isin(o[o.arm == "Treatment"].outlet), q, 1000)
    if i == 24:
        for name in ["promotions", "trade_spend", "experiments"]:
            t[name] = t[name].iloc[:0]
        s["exposure"] = ""
        o["campaign"] = ""
    if i == 27:
        t["products"] = t["products"].iloc[:1]
        p["related"] = ""
        t["sales"] = s[main]
    return t


if __name__ == "__main__":
    for line in open("documentation/files.txt"):
        name = line.strip()
        if name.endswith("/"):
            folder = base / name
            folder.mkdir(exist_ok=True)
            j = int(name[:2])
            continue
        if not name or name.startswith("TEST"):
            continue
        path = folder / name
        if j in [1, 2]:
            if name.endswith("csv"):
                t[name.split(".")[0].replace("_template", "")].to_csv(path, index=False)
                continue
            t = generate(
                n={"small": 4, "medium": 25, "complete": 90 if j == 2 else 2}[
                    name.split("_")[0]
                ],
                k=6,
            )
            book(path, t)
        if j in (3, 5):
            i = int(name[:2]) if j == 3 else 0
            if j == 5:
                i = 21 + [
                    x.strip()
                    for x in open("documentation/files.txt")
                    .read()
                    .split("05_edge_cases/")[1]
                    .split("06_expected")[0]
                    .splitlines()
                    if x.strip()
                ].index(name)
            t = fixture(i)
            if i in [5, 6, 7, 10, 11, 12, 13, 14, 15, 16, 17, 31]:
                t = generate(n=30 if i in [5, 6, 7, 12, 13, 14, 15, 16] else 3, k=10)
                if i in [10, 11]:
                    e = t["experiments"]
                    e["post"] = (
                        t["outlets"].groupby(["campaign", "arm"]).cumcount().to_numpy()
                        + 100
                        + (
                            e.outlet.isin(t["outlets"].query("arm=='Treatment'").outlet)
                            * (20 if i == 10 else 0)
                        )
                    )
                    s = t["sales"]
                    o = t["outlets"].set_index("outlet")
                    p = t["promotions"].set_index("campaign")
                    cid = s.outlet.map(o.campaign)
                    mask = s.sku.eq(cid.map(p.sku)) & s.date.between(
                        pd.to_datetime(cid.map(p.start)), pd.to_datetime(cid.map(p.end))
                    )
                    s.loc[mask, "units"] = s.outlet.map(e.set_index("outlet").post)[
                        mask
                    ]
                    s["net"] = s.units * s.realized
                    s["gross"] = s.units * s.price
                    for k, r in t["trade_spend"].iterrows():
                        a = s[s.exposure == r.campaign]
                        if r.kind == "Price":
                            t["trade_spend"].loc[k, "amount"] = round(
                                a.gross.sum() - a.net.sum(), 2
                            )
                        if r.kind == "Variable":
                            t["trade_spend"].loc[k, "amount"] = round(
                                a.units.sum() * p.loc[r.campaign, "variable"], 2
                            )
            if i == 29:
                t["promotions"]["minimumSpend"] = 12000000
            if i == 30:
                t["promotions"]["budget"] = 0
            book(path, t)
        if j == 4:
            t = fixture(1)
            s = t["sales"].reset_index(drop=True)
            t["sales"] = s
            f = s
            if name.startswith("missing_required"):
                t["sales"] = s.drop(columns="units")
            if name.startswith("duplicate_transactions"):
                s.loc[1, "transaction"] = s.transaction.iloc[0]
            if name.startswith("negative"):
                s.loc[0, ["units", "gross", "net"]] = [-1, -100, -100]
            if name.startswith("invalid_dates"):
                s["date"] = "bad"
            if name.startswith("invalid_sku"):
                s["sku"] = "UNKNOWN"
            if name.startswith("invalid_campaign"):
                t["promotions"]["start"] = "2025-01-01"
            if name.startswith("missing_prices"):
                s["price"] = np.nan
            if name.startswith("inconsistent"):
                s.loc[0, "net"] = 1
            if name.startswith("invalid_discount"):
                f = t["promotions"]
                f["discount"] = 1.2
            if name.startswith("empty"):
                t["sales"] = s.iloc[:0]
            if name.startswith("incorrect"):
                s["currency"] = "USD"
            if name.startswith("duplicate_outlet"):
                f = t["outlets"]
                f["outlet"] = 1
            if name.endswith("csv"):
                f.to_csv(path, index=False)
            else:
                book(path, t)
        if j == 7:
            if name.endswith("gz"):
                pd.read_parquet(root / "sales.parquet").to_csv(
                    path,
                    index=False,
                    compression={"method": "gzip", "compresslevel": 2, "mtime": 0},
                )
            if name.endswith("xlsx"):
                book(
                    path,
                    {
                        k: pd.read_parquet(root / (k + ".parquet"))
                        for k in keys
                        if k != "sales"
                    },
                )
            if name.endswith("json"):
                path.write_text(
                    json.dumps(dict(seed=73, campaigns=720, outletsPerCampaign=20))
                )
