from app import *
from reports import report

c = dict(weight=0.5, window=14, **{"from": "2026-01-01", "to": "2026-12-31"})
f = select(context(str(root), c), c)
p = plan(f, {})
v = plan(f, {"objective": "units"})
for fmt, name in zip(
    ["xlsx", "pdf", "pptx"],
    ["analytical_report", "executive_report", "management_presentation"],
):
    out = report(
        fmt,
        f,
        "Simulated Bangladesh",
        dict(
            filters=c,
            plan=p,
            scenarios=[{**x["result"], "strategy": x["objective"]} for x in [p, v]],
        ),
        dataset(str(root))[0],
    )
    Path("test_files/08_sample_exports/sample_" + name + "." + fmt).write_bytes(out)
