from flask import g, Flask, request, send_file, send_from_directory, Response
from models import *
from optimize import plan, dimensions
from imports import read, validate, schema
import os, uuid, sqlite3, requests, traceback
from dotenv import load_dotenv
from io import BytesIO

load_dotenv()
app = Flask(__name__)
app.config.update(
    MAX_CONTENT_LENGTH=150_000_000, TRUSTED_HOSTS=["localhost", "127.0.0.1"]
)


def db():
    con = sqlite3.connect(os.getenv("DB", "data/state.db"))
    con.executescript(
        "CREATE TABLE IF NOT EXISTS history(path TEXT PRIMARY KEY,name TEXT);CREATE TABLE IF NOT EXISTS scenarios(id TEXT PRIMARY KEY,path TEXT,name TEXT,body TEXT);CREATE TABLE IF NOT EXISTS active(path TEXT);"
    )
    g.connection = con
    return con


@app.teardown_appcontext
def close_db(error):
    con = g.pop("connection", None)
    if con is not None:
        con.close()


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, np.generic):
        return clean(x.item())
    if isinstance(x, float) and not np.isfinite(x):
        return None
    return x


def reply(x):
    return Response(
        json.dumps(clean(x), default=str, ensure_ascii=False),
        mimetype="application/json",
    )


def rows(f):
    return f.to_dict("records")


def select(f, c, compare=False):
    if f.empty:
        return f
    for k in dimensions + ["state"]:
        if c.get(k):
            f = f[f[k].isin(c[k])]
    left, right = ("prior", "until") if compare else ("from", "to")
    return f[(f.start >= (c.get(left) or "")) & (f.start <= (c.get(right) or "9999"))]


def summary(f):
    return rows(aggregate(f))[0] if len(f) else {}


def context(path, c):
    return frame(
        path,
        int(c.get("window", 14)),
        c.get("benchmark", False),
        float(c.get("weight", 0.5)),
    )


def insights(f, p=None):
    if not len(f):
        return {}
    s = summary(f)
    m = aggregate(f, "method").sort_values("profit")
    b = m.iloc[-1]
    ans = {
        "profit": f"{b.method} ranked first by incremental profit at BDT {b.profit:,.0f}. Review campaign mix before expanding.",
        "cannibalisation": f"Estimated substitution cost BDT {s['cannibalisation']:,.0f} across {s['displaced']:,.0f} units. Validate the attribution with matched stores.",
        "forecast": "Rolling validation residuals describe historical error. A new channel mix or festival shift may change demand. Pilot before scaling.",
    }
    a = f[(f.profit < 0) & (f.revenue > 0)]
    x = (a if len(a) else f).sort_values("profit").iloc[0]
    ans["campaign"] = (
        f"{x.campaign} · {x['name']} changed net revenue by BDT {x.revenue:,.0f}. Price concessions of BDT {x.concession:,.0f} are already in sales. After BDT {x.expenses:,.0f} of separate costs and BDT {x.dip + x.cannibalisation:,.0f} of estimated losses, profit changed by BDT {x.profit:,.0f}."
    )
    ans["break"] = (
        f"{x.campaign} needs {x.requiredUplift:.1%} uplift versus {x.uplift:.1%} observed. Check unit margin before repeating."
        if pd.notna(x.requiredUplift)
        else "Break-even uplift unavailable. Check baseline and unit margin."
    )
    a = f[f.method == methods[0]]
    if len(a):
        y = aggregate(a, "channel").sort_values("uplift").iloc[-1]
        ans["channel"] = (
            f"{y.channel} led retailer incentives with {y.uplift:.1%} uplift. Channel mix can confound this comparison."
        )
    if p and "result" in p:
        r = p["result"]
        ans["optimizer"] = (
            f"The {p['objective']} plan forecasts BDT {r['profit']:,.0f} profit. Binding limits include {', '.join(p['binding']) or 'no aggregate limits'}. Check the next tranche before increasing spend."
        )
    return ans


@app.errorhandler(Exception)
def issue(e):
    traceback.print_exc()
    return reply({"error": str(e)}), 400


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/files/<path:name>")
def files(name):
    return send_from_directory("test_files", name, as_attachment=True)


@app.post("/api/<op>")
def api(op):
    if request.headers.get("Origin") and request.headers[
        "Origin"
    ] != request.host_url.rstrip("/"):
        raise ValueError("Local requests only")
    con = db()
    path = (con.execute("select path from active").fetchone() or [str(root)])[0]
    body = request.get_json(silent=True) or {}
    c = body.get("filters") or {}
    opt = body.get("config", {})
    if op == "preview":
        files = request.files.getlist("files")
        t, m = read(files, json.loads(request.form.get("mapping", "{}")))
        errors, num, warnings = validate(t)
        total = sum(map(len, t.values()))
        token = uuid.uuid4().hex
        if errors and not num:
            num = total
        if not errors:
            save(t, Path(os.getenv("UPLOAD_DIR", "data")) / token)
            context(str(Path(os.getenv("UPLOAD_DIR", "data")) / token), {})
        return reply(
            dict(
                warningRows=total if warnings else 0,
                errors=errors,
                invalid=num,
                valid=total - num,
                total=total,
                warnings=warnings,
                token=token,
                mapping=m,
                types={
                    k: {j: str(y) for j, y in v.dtypes.items()} for k, v in t.items()
                },
                sample={k: rows(v.head(4)) for k, v in t.items()},
            )
        )
    if op in ["restore", "confirm", "generate"]:
        if op == "restore":
            path = str(root)
            name = "Simulated · Bangladesh"
        elif op == "generate":
            path = "data/" + uuid.uuid4().hex
            save(generate(int(body["seed"])), Path(path))
            name = "Simulated · seed " + str(body["seed"])
        else:
            path = str(
                Path(os.getenv("UPLOAD_DIR", "data")) / uuid.UUID(body["token"]).hex
            )
            name = "Uploaded · " + body["name"][:90]
            if not Path(path).is_dir():
                raise ValueError("Validate first")
        with con:
            con.execute("delete from active")
            con.execute("insert into active values(?)", (path,))
            con.execute("insert or replace into history values(?,?)", (path, name))
        return reply(True)
    if op == "save":
        with con:
            con.execute(
                "insert or replace into scenarios values(?,?,?,?)",
                (
                    uuid.UUID(body["id"]).hex if body.get("id") else uuid.uuid4().hex,
                    path,
                    body["name"],
                    json.dumps(body["snapshot"]),
                ),
            )
    if op == "delete":
        with con:
            con.execute(
                "delete from scenarios where id=? and path=?", (body["id"], path)
            )
    scenarios = [
        dict(id=i, name=n, **json.loads(b))
        for i, n, b in con.execute(
            "select * from (select id,name,body from scenarios where path=? order by rowid desc)",
            (path,),
        )
    ]
    if op in ["save", "delete"]:
        return reply(scenarios)
    t, p, d, count = dataset(path)
    full = context(path, c)
    f = select(full, c)
    label = (
        con.execute("select name from history where path=?", (path,)).fetchone()
        or ["Simulated · Bangladesh"]
    )[0]
    if op == "meta":
        return reply(
            dict(
                label=label,
                brands=int(t["products"].brand.nunique()) if "products" in t else 0,
                count=count,
                counts={k: len(x) for k, x in t.items()},
                history=[v[0] for v in con.execute("select name from history")],
                options=rows(full[dimensions + ["name", "product", "start", "state"]])
                if len(full)
                else [],
                schema=schema(),
                scenarios=scenarios,
                files=[
                    str(x.relative_to("test_files"))
                    for x in sorted(Path("test_files").glob("*/*"))
                    if x.is_file()
                ],
                ai=bool(os.getenv("AI_KEY")),
            )
        )
    if not len(f):
        return reply(dict(empty=True))
    if op == "view":
        groups = {
            k: rows(aggregate(f, k))
            for k in ["month", "brand", "method", "channel", "division", "district"]
        }
        return reply(
            dict(
                total=summary(f),
                prior=summary(select(full, c, True)),
                groups=groups,
                rows=rows(f),
                notes=insights(f),
                ledger=rows(
                    t["trade_spend"][t["trade_spend"].campaign.isin(f.campaign)]
                ),
            )
        )
    if op == "timeline":
        x = f.iloc[0]
        a = d[
            (d.campaign == x.campaign)
            & (~d.other)
            & (d.day < x.duration + c.get("window", 14))
        ]
        b = a.pivot(index="day", columns="arm", values="units")
        before = b[b.index < 0].mean()
        b["baseline"] = (
            before.Treatment
            if c.get("benchmark") or not before.Control
            else b.Control * before.Treatment / before.Control
        )
        return reply(rows(b.rename(columns={"Treatment": "actual"}).reset_index()))
    if op == "forecast":
        return reply(forecast(path, f, {**opt, **c}))
    if op == "elasticity":
        info = elasticity(f)
        if "beta" in info and np.isfinite(info["beta"]):
            out = []
            for change in range(-25, 26):
                q = f.baseline * (1 + change / 100) ** info["beta"]
                v = q * f.price * (1 + change / 100)
                con = v - q * f.cost
                out.append(
                    dict(
                        change=change,
                        actual=q.sum(),
                        net=v.sum(),
                        contribution=con.sum(),
                        profit=con.sum() - f.baseContribution.sum(),
                        arc=arc(f.baseline.sum(), q.sum(), 100, 100 + change),
                    )
                )
            info["curve"] = out
        return reply(info)
    if op == "incentive":
        return reply(incentives(f, opt))
    if op == "experiment":
        e = t["experiments"].merge(t["outlets"][["outlet", "arm"]])
        return reply(experiment(e[e.campaign == opt.pop("campaign")], **opt))
    if op == "plan":
        return reply(plan(f, opt))
    if op == "analyst":
        q = body["question"].lower()
        notes = insights(f, body.get("plan"))
        if body.get("scenarios"):
            best = max(body["scenarios"], key=lambda x: x["profit"])
            notes["scenario"] = (
                f"{best['strategy']} leads the selected plans on forecast profit at BDT {best['profit']:,.0f}. Compare budgets and eligibility before deciding."
            )
        key = next(
            (
                v
                for words, v in [
                    ("scenario select", "scenario"),
                    ("optim allocation", "optimizer"),
                    ("channel responsive", "channel"),
                    ("cannibal substitution", "cannibalisation"),
                    ("forecast uncertainty", "forecast"),
                    ("break minimum", "break"),
                    ("mechanism highest", "profit"),
                ]
                if any(w in q for w in words.split())
            ),
            "campaign",
        )
        mode = "Rule-based insights"
        if body.get("online") and os.getenv("AI_KEY"):
            try:
                ctx = dict(
                    filters=c,
                    metrics=summary(f),
                    campaigns=rows(f.head(3)),
                    warnings=[
                        "Observational estimates. Verify assignment and response."
                    ],
                    scenarios=body.get("scenarios"),
                    evidence=notes,
                    context=body.get("context"),
                    question=q,
                    plan=body.get("plan"),
                )
                result = (
                    requests.post(
                        os.environ["AI_URL"],
                        headers={"Authorization": "Bearer " + os.environ["AI_KEY"]},
                        json=dict(
                            model=os.environ["AI_MODEL"],
                            messages=[
                                dict(
                                    role="system",
                                    content="Choose the most relevant evidence key. Return only the key.",
                                ),
                                dict(
                                    role="user",
                                    content=json.dumps(clean(ctx), default=str),
                                ),
                            ],
                        ),
                        timeout=15,
                    )
                    .json()["choices"][0]["message"]["content"]
                    .strip()
                )
                if result in notes:
                    key = result
                    mode = "AI-selected verified insight"
            except Exception:
                mode += " · provider unavailable"
        return reply(
            dict(
                mode=mode,
                text=notes.get(key, "No supporting results in this selection."),
            )
        )
    if op == "export":
        from reports import report

        fmt = body["format"]
        return send_file(
            BytesIO(report(fmt, f, label, body, t)),
            download_name="PromoPilot." + fmt,
            as_attachment=True,
        )
    raise ValueError("Unknown operation")


if __name__ == "__main__":
    if not root.exists():
        save(generate())
    app.run(port=int(os.getenv("PORT", 5080)), host="127.0.0.1")
