from pathlib import Path
import numpy as np, pandas as pd, json

root = Path("data/demo")
geo = pd.DataFrame(
    [x["properties"] for x in json.load(open("static/map.json"))["features"]]
).rename(columns={"name": "district"})
geo["districtId"] = np.arange(64) + 1
geo["divisionId"] = pd.factorize(geo.division)[0] + 1
geo["urban"] = np.where(
    geo.district.isin(
        [
            "Dhaka",
            "Gazipur",
            "Chattogram",
            "Khulna",
            "Sylhet",
            "Narayanganj",
            "Rajshahi",
        ]
    ),
    0.83,
    0.24 + geo.districtId % 7 * 0.045,
)
channels = [
    "General Trade",
    "Modern Trade",
    "Wholesale",
    "E-commerce",
    "Convenience Stores",
]
methods = [
    "Retailer incentives",
    "Consumer discounts",
    "Visibility campaigns",
    "Product bundling",
    "Sampling campaigns",
]
brands = "Velora Dermelle Fresvia Silkena Rootiva Purevia Brightora Cleansio Nutrelle Savora Leafora Dentiva Mintelle Hygiora Safelyn".split()
cats = [
    "Personal care",
    "Hair care",
    "Home care",
    "Food & beverages",
    "Oral care",
    "Hygiene",
]


def generate(seed=73, n=720, k=20):
    r = np.random.default_rng(seed)
    products = []
    promos = []
    outlets = []
    experiments = []
    sales = []
    ledger = []
    for i, b in enumerate(brands):
        for j in range(10):
            cat = [0, 0, 0, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 5, 5][i]
            p = round(
                [6, 32, 65, 115, 170, 250, 320, 395, 540, 720][j] * (0.8 + i % 4 * 0.12)
            )
            variant = [
                "Trial",
                "Mini",
                "Fresh",
                "Classic",
                "Care",
                "Plus",
                "Premium",
                "Duo",
                "Family",
                "Max",
            ][j]
            pack = [
                "6g sachet",
                "30g",
                "60g",
                "100g",
                "150g",
                "200g",
                "250g",
                "2 × 150g",
                "500g",
                "3 × 250g",
            ][j]
            products.append(
                dict(
                    sku=f"S{i * 10 + j + 1:03}",
                    brandId=i + 1,
                    brand=b,
                    category=cats[cat],
                    product=b
                    + " "
                    + ["wash", "shampoo", "cleaner", "blend", "toothpaste", "soap"][cat]
                    + " "
                    + variant,
                    variant=variant,
                    pack=pack,
                    price=p,
                    cost=round(p * r.uniform(0.46, 0.68), 2),
                    launch="2023-12-15" if j == 9 else "2020-01-01",
                    status="Active",
                )
            )
    for i in range(n):
        month = i // 20
        start = pd.Timestamp("2024-01-08") + pd.DateOffset(months=month, days=i % 6)
        dur = int(r.choice([7, 10, 14]))
        cid = f"C{i + 1:04}"
        d = geo.iloc[(i * 19 + i // 64) % 64]
        urban = d.urban
        c = int(
            r.choice(
                5,
                p=[
                    0.55 - 0.32 * urban,
                    0.04 + 0.19 * urban,
                    0.21,
                    0.02 + 0.13 * urban,
                    0.18,
                ],
            )
        )
        m = int(r.integers(5))
        a = (i * 47) % 150
        prod = products[a]
        sub = products[a ^ 1]
        p = prod["price"]
        cost = prod["cost"]
        discount = (
            float(r.choice([0.05, 0.08, 0.1, 0.15, 0.2]))
            if m == 1
            else 0.04
            if m == 3
            else 0
        )
        rate = float(r.choice([0.015, 0.03, 0.05, 0.075])) if m == 0 else 0
        effort = r.uniform(0.4, 2.4) * (1 + month // 12 * 0.16)
        base = (
            (90 + 12 * (a // 10 % 5))
            * [1, 1.6, 3, 0.75, 0.84][c]
            * (1 + urban * 0.52)
            * (130 / p) ** 0.73
            * (1 + month * 0.005)
            * (1 + d.districtId % 4 * 0.04)
        )
        elasticity = 1.1 + (a % 7) * 0.26 + 0.6 * (1 - urban)
        spend = base * p * k / 2 * dur * 0.036 * effort
        fixed = round(spend * [0.12, 0.08, 1, 0.58, 1.3][m], 2)
        v = p * rate
        response = (
            [
                0.48 * (1 - np.exp(-rate * 35)),
                (1 - discount) ** (-elasticity) - 1,
                0.33 * (1 - np.exp(-effort)),
                0.42 * (1 - np.exp(-effort)),
                0.25 * (1 - np.exp(-effort)),
            ][m]
            * [1, 1.24, 0.8, 1.15, 0.9][c]
            * r.uniform(0.16, 1.7)
            * (12 / dur) ** 0.22
        )
        days = np.arange(-7, dur + 28)
        dates = start + pd.to_timedelta(days, unit="D")
        live = (days >= 0) & (days < dur)
        treated = r.permutation(k) < k // 2
        ids = np.arange(i * k + 1, (i + 1) * k + 1)
        size = r.uniform(0.8, 1.2, k)
        for l, o in enumerate(ids):
            outlets.append(
                dict(
                    outlet=int(o),
                    districtId=d.districtId,
                    channel=channels[c],
                    size=size[l],
                    area="Urban" if r.random() < urban else "Rural",
                    campaign=cid,
                    arm="Treatment" if treated[l] else "Control",
                )
            )
        season = (
            1
            + 0.12 * np.cos((dates.month.to_numpy() - a // 10 % 2 * 6) * np.pi / 6)
            + 0.04 * (dates.day_of_week.to_numpy() > 4)
        )
        festival = (
            dates
            - pd.Timestamp(["2024-04-10", "2025-03-31", "2026-03-20"][month // 12])
        ).days.to_numpy()
        season += ((festival >= -30) & (festival < 0)) * (
            0.22 if 80 <= a < 110 else 0.09
        ) + 0.2 * (abs(festival) < 5)
        for other, item in enumerate([prod, sub]):
            expo = treated[:, None] & live
            effect = 1 + expo * response * (-r.uniform(0.03, 0.48) if other else 1)
            if not other:
                effect -= (
                    treated[:, None]
                    * (days >= dur)
                    * np.exp(-np.maximum(0, days - dur) / 8)
                    * min(0.66, response * r.uniform(0.05, 0.85))
                )
            price = item["price"]
            realized = np.where(
                expo & (other == 0), price * (1 - discount), float(price)
            ).round(2)
            units = r.poisson(
                base
                * (0.88 if other else 1)
                * size[:, None]
                * season
                * effect
                * r.lognormal(0, 0.14, effect.shape)
            )
            sales.append(
                pd.DataFrame(
                    dict(
                        date=np.tile(dates.values, k),
                        outlet=np.repeat(ids, len(days)),
                        sku=item["sku"],
                        units=units.ravel(),
                        price=price,
                        realized=realized.ravel(),
                        cost=item["cost"],
                        gross=units.ravel() * price,
                        net=(units * realized).ravel().round(2),
                        exposure=np.where(expo.ravel() & (other == 0), cid, ""),
                    )
                )
            )
            if not other:
                q = units[expo].sum()
                actual = round(fixed + v * q + p * discount * q, 2)
                for l, o in enumerate(ids):
                    experiments.append(
                        dict(
                            campaign=cid,
                            outlet=int(o),
                            pre=units[l, :7].mean(),
                            post=units[l, live].mean(),
                            trial=int(
                                r.random() < (0.18 + treated[l] * response * 0.4)
                            ),
                        )
                    )
        promos.append(
            dict(
                campaign=cid,
                name=prod["brand"]
                + " "
                + ["Rewards", "Price drop", "Spotlight", "Combo", "Discovery"][m]
                + " · "
                + d.district,
                sku=prod["sku"],
                related=sub["sku"],
                method=methods[m],
                start=str(start.date()),
                end=str((start + pd.Timedelta(days=dur - 1)).date()),
                planned=round(
                    (fixed + (v + p * discount) * dur * k / 2 * base * 1.3)
                    * r.uniform(0.86, 1.25),
                    2,
                ),
                discount=discount,
                rate=rate,
                fixed=fixed,
                variable=v,
                objective="Adoption" if m == 4 else "Growth",
                state="Completed",
                stock=int(base * dur * 3),
                population=int(base * dur * 9),
                new=int(a % 10 == 9),
                available=int(base * dur * k * 2),
            )
        )
        for typ, val in [
            ("Fixed", fixed),
            ("Variable", v * q),
            ("Price", p * discount * q),
        ]:
            ledger.append(
                dict(
                    entry=cid + typ,
                    campaign=cid,
                    date=str(start.date()),
                    kind=typ,
                    amount=round(val, 2),
                )
            )
    s = pd.concat(sales, ignore_index=True)
    s.insert(0, "transaction", s.index + 1)
    s = s[s.date < "2027-01-01"]
    return dict(
        geography=geo,
        products=pd.DataFrame(products),
        outlets=pd.DataFrame(outlets),
        promotions=pd.DataFrame(promos),
        sales=s,
        trade_spend=pd.DataFrame(ledger),
        experiments=pd.DataFrame(experiments),
    )


def save(t, path=root):
    path.mkdir(parents=True, exist_ok=True)
    for name, f in t.items():
        f.to_parquet(path / (name + ".parquet"), index=False)


if __name__ == "__main__":
    import sys

    t = generate(int(sys.argv[1]) if len(sys.argv) > 1 else 73)
    save(t)
    print(len(t["sales"]))
