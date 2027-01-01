from check_files import *
from app import app, context, select
from openpyxl import load_workbook
from pypdf import PdfReader
from pptx import Presentation
import pytest, time

base = Path("test_files")


@pytest.mark.parametrize(
    "p",
    [p for p in sorted(base.glob("0[12345]*/*")) if p.suffix in [".csv", ".xlsx"]],
    ids=lambda p: p.name,
)
def test_imports(p):
    errors = check([p])
    assert bool(errors) == p.parent.name.startswith("04"), errors


def test_csv():
    assert not check(list(base.glob("02*/*.csv")))


def test_bulk():
    assert not check([p for p in base.glob("07*/*") if p.suffix != ".json"])


def test_api(tmp_path, monkeypatch):
    monkeypatch.setenv("DB", str(tmp_path / "local.db"))
    c = app.test_client()
    filters = {"brand": ["Velora"], "from": "2026-01-01"}

    def api(op, **kw):
        response = c.post("/api/" + op, json=dict(filters=filters, **kw))
        assert response.status_code == 200, response.data[:300]
        return response.data if op == "export" else response.json

    for i in range(3):
        start = time.perf_counter()
        v = api("view")
        print("view", time.perf_counter() - start)
    assert {r["brand"] for r in v["rows"]} == {"Velora"}
    p = api("plan", config={"budget": 50000})
    api(
        "save",
        name="Trial",
        snapshot=dict(plan=p, filters=filters, config={"budget": 50000}),
    )
    assert api("meta")["scenarios"][0]["plan"]["result"] == p["result"]
    x = load_workbook(BytesIO(api("export", format="xlsx", plan=p)), data_only=True)
    ws = x["Executive Summary"]
    assert ws["B4"].value == pytest.approx(v["total"]["spend"])
    assert x["Financial Reconciliation"]["L4"].value == pytest.approx(
        v["rows"][0]["profit"]
    )
    pdf = PdfReader(BytesIO(api("export", format="pdf", plan=p)))
    assert len(pdf.pages) == 6
    assert f"{v['total']['profit']:,.0f}" in pdf.pages[0].extract_text()
    ppt = Presentation(BytesIO(api("export", format="pptx", plan=p)))
    assert len(ppt.slides) == 12 and any(x.has_chart for x in ppt.slides[1].shapes)
    assert ppt.slides[1].shapes[-1].chart.series[0].values[0] == pytest.approx(
        v["total"]["spend"]
    )


def test_independent_references():
    import json

    expected = json.loads(
        next(base.glob("06*/expected_financial_results.json")).read_text()
    )
    for case in expected:
        n = case.pop("case")
        p = next(base.glob(f"03*/{n:02}_*"))
        t, _ = read([FileStorage(open(p, "rb"), filename=p.name)])
        assert not validate(t)[0]
        row = evaluate(*panel(t)).iloc[0]
        for k, v in case.items():
            assert row[k] == pytest.approx(v)


def test_formula_safety():
    import xlsxwriter

    f = BytesIO()
    with xlsxwriter.Workbook(f) as w:
        w.add_worksheet("sales").write_formula(0, 0, "=1+1")
    f.seek(0)
    with pytest.raises(ValueError, match="Formulas"):
        read([FileStorage(f, filename="a.xlsx")])
