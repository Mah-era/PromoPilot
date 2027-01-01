from io import BytesIO
import zipfile, re
from generate import *

keys = dict(
    products="sku",
    geography="districtId",
    sales="transaction",
    outlets="outlet",
    promotions="campaign",
    trade_spend="entry",
    experiments="campaign outlet",
)


def schema():
    import pyarrow.parquet as pq

    return {k: pq.read_schema(root / (k + ".parquet")).names for k in keys}


def read(files, mapping={}):
    tables = {}
    suggest = {}
    for f in files:
        name = f.filename.lower()
        if name.endswith(".xlsx"):
            with zipfile.ZipFile(f) as z:
                if sum(x.file_size for x in z.infolist()) > 200000000:
                    raise ValueError("Workbook exceeds unpacked limit")
                for x in z.namelist():
                    if x.startswith("xl/worksheets/") and re.search(
                        rb"<f[ >]", z.read(x)
                    ):
                        raise ValueError("Formulas are blocked. Paste values only.")
            f.seek(0)
            parts = pd.read_excel(f, sheet_name=None, keep_default_na=False)
        elif name.endswith((".csv", ".csv.gz")):
            df = pd.read_csv(
                f,
                compression="gzip" if name.endswith(".gz") else None,
                keep_default_na=False,
            )
            parts = {
                max(
                    schema(),
                    key=lambda x: len(
                        set(schema()[x]) & set(df.rename(columns=mapping))
                    ),
                ): df
            }
        else:
            raise ValueError("Choose XLSX, CSV or CSV.GZ")
        for k, v in parts.items():
            k = k.lower()
            if k in tables or k not in keys:
                raise ValueError("Duplicate or unsupported table " + k)
            for col in v:
                for field in schema()[k]:
                    if re.sub("[ _]", "", str(col)).lower() == field.lower():
                        suggest[col] = field
            v = v.rename(columns={**suggest, **mapping})
            for col in [
                "sku",
                "related",
                "campaign",
                "exposure",
                "brand",
                "product",
                "name",
                "entry",
                "district",
                "division",
            ]:
                if col in v and not v.columns.duplicated().any():
                    v[col] = v[col].astype(str)
            tables[k] = v
    return tables, suggest


def validate(t):
    errors = []
    bad = set()
    warnings = []

    def flag(mask, msg):
        rows = np.flatnonzero(mask)
        if len(rows):
            errors.append(
                f"{k} · {msg} · {len(rows)} rows · lines "
                + ", ".join(str(i + 2) for i in rows[:50])
            )
            bad.update((k, i) for i in rows)

    for k, f in t.items():
        missing = set(schema()[k]) - set(f)
        if missing:
            errors.append(k + " missing " + ", ".join(sorted(missing)))
            continue
        if f.columns.duplicated().any():
            errors.append("Duplicate column")
            continue
        if f.empty and k in ("sales", "products", "outlets"):
            errors.append(k + " empty dataset")
            continue
        flag(f.duplicated(keys[k].split()), "duplicate ID")
        for col in f:
            a = f[col]
            if col not in ["related", "exposure"] and not (
                k == "outlets" and col == "campaign"
            ):
                flag(a.isna() | (a == ""), "missing " + col)
            if col in ["outlet", "districtId", "divisionId", "brandId", "transaction"]:
                flag(
                    a.astype(str).str.contains(r"[^a-zA-Z0-9_:-]"), "invalid ID " + col
                )
            if col in "date launch start end".split():
                b = pd.to_datetime(a, errors="coerce", format="mixed")
                flag(b.isna(), "invalid " + col)
                f[col] = b if k == "sales" else b.dt.strftime("%Y-%m-%d")
            elif (
                col
                in "size urban units price realized cost gross net planned discount rate fixed variable stock population available new amount pre post trial budget minimumSpend".split()
            ):
                b = pd.to_numeric(a, errors="coerce")
                flag(~np.isfinite(b) | (b < 0), "invalid " + col)
                f[col] = b
                if col in ["price", "size"]:
                    flag(b <= 0, "invalid " + col)
                if col in ["rate", "discount", "trial", "new", "urban"]:
                    flag(b > 1, "invalid percentage " + col)
                if col in ["new", "trial", "units", "stock", "available", "population"]:
                    flag(b % 1 != 0, "expected whole " + col)
            elif col == "currency":
                flag(a != "BDT", "unsupported currency")
            elif a.dtype.kind in "OU" or str(a.dtype) == "str":
                flag(
                    a.astype(str).str.contains(r"^\s*[=+@\-]|[<>]", regex=True),
                    "unsafe text",
                )
        for col, allowed in dict(
            category=cats,
            method=methods,
            channel=channels,
            arm=["Treatment", "Control"],
            kind=["Price", "Fixed", "Variable"],
        ).items():
            if col in f:
                flag(~f[col].isin(allowed), "unknown " + col)
        for col, master in dict(
            sku="products",
            related="products",
            outlet="outlets",
            districtId="geography",
            campaign="promotions",
            exposure="promotions",
        ).items():
            if col in f and master in t and master != k and keys[master] in t[master]:
                flag(
                    (f[col] != "") & ~f[col].isin(t[master][keys[master]]),
                    "invalid " + col + " reference",
                )
        if k == "sales":
            flag(f.duplicated(["date", "outlet", "sku"]), "duplicate daily exposure")
            flag(
                (abs(f.gross - f.units * f.price) > 0.0050001)
                | (abs(f.net - f.units * f.realized) > 0.0050001)
                | (f.realized > f.price),
                "inconsistent financial values",
            )
        if k == "promotions":
            flag(f.end < f.start, "invalid campaign period")
    if "sales" in t and "products" not in t and "sku" in t["sales"]:
        k = "sales"
        flag(
            ~t[k].sku.isin(pd.read_parquet(root / "products.parquet").sku),
            "invalid sku reference",
        )
    if not errors and set(keys) <= set(t):
        k = "sales"
        s = t[k]
        p = t["promotions"].set_index("campaign")
        o = t["outlets"].set_index("outlet")
        cid = s.outlet.map(o.campaign)
        active = (
            cid.ne("")
            & s.sku.eq(cid.map(p.sku))
            & s.date.between(
                pd.to_datetime(cid.map(p.start)), pd.to_datetime(cid.map(p.end))
            )
            & s.outlet.map(o.arm).eq("Treatment")
        )
        flag(
            (active & s.exposure.ne(cid)) | (~active & s.exposure.ne("")),
            "exposure mismatch",
        )
        k = "experiments"
        e = t[k]
        flag(e.outlet.map(o.campaign) != e.campaign, "assignment mismatch")
        if len(p):
            k = "promotions"
            groups = o.groupby("campaign")
            flag(
                groups.arm.nunique().reindex(p.index).fillna(0) < 2,
                "missing control or treatment",
            )
            flag(
                (groups.channel.nunique().reindex(p.index) > 1)
                | (groups.districtId.nunique().reindex(p.index) > 1),
                "split mixed markets into separate campaigns",
            )
            before = s.date < pd.to_datetime(cid.map(p.start))
            hasPre = cid[before & s.sku.eq(cid.map(p.sku))].value_counts()
            flag(hasPre.reindex(p.index, fill_value=0) == 0, "missing pre-period sales")
            flag(p.sku == p.related, "self substitution")
            flag(
                (
                    s[active].groupby("exposure").price.mean().reindex(p.index)
                    - p.sku.map(t["products"].set_index("sku").price)
                ).abs()
                > 0.001,
                "standard price mismatch",
            )
            k = "promotions"
            q = (
                s[active]
                .groupby("exposure")[["units", "gross", "net"]]
                .sum()
                .reindex(p.index)
            )
            flag(q.units.isna(), "missing treatment sales")
            ledger = (
                t["trade_spend"]
                .groupby(["campaign", "kind"])
                .amount.sum()
                .unstack()
                .reindex(index=p.index, columns=["Fixed", "Variable", "Price"])
                .fillna(0)
            )
            for typ, val in [
                ("Fixed", p.fixed),
                ("Variable", p.variable * q.units),
                ("Price", q.gross - q.net),
            ]:
                flag(abs(ledger[typ] - val) > 0.0050001, "ledger mismatch " + typ)
            flag(abs(q.gross * (1 - p.discount) - q.net) > 0.01, "discount mismatch")
            if p.empty:
                warnings.append("No campaigns")
    elif not errors:
        warnings.append(
            "Incomplete panel. Add "
            + ", ".join(set(keys) - set(t))
            + " to unlock campaign analysis."
        )
    return errors, len(bad), warnings
