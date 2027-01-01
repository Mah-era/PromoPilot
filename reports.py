from io import BytesIO
import json, textwrap
from models import *
from optimize import plan
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE

pdfmetrics.registerFont(TTFont("Bengali", "static/bengali.ttf"))


def bdt(x):
    return f"BDT {x:,.0f}"


def pct(x):
    return f"{x:.1%}" if pd.notna(x) else "unavailable"


def report(fmt, f, label, body, t):
    buf = BytesIO()
    s = aggregate(f).iloc[0]
    m = aggregate(f, "method").sort_values("profit", ascending=False)
    ch = aggregate(f, "channel")
    c = body.get("filters", {})
    conf = body.get("config", {})
    p = body.get("plan") or plan(f, conf)
    r = p.get("result")
    a = pd.DataFrame(p.get("allocation", []))
    b = pd.DataFrame(body.get("scenarios", []))
    comp = pd.DataFrame(p.get("comparison", []))
    filters = " / ".join(
        k + " " + ", ".join(map(str, v))
        for k, v in c.items()
        if isinstance(v, list) and v
    )
    settings = json.dumps(c, ensure_ascii=False)
    scope = f"{label}   /   {f.start.min()} to {f.start.max()}   /   {len(f)} campaigns"
    if filters:
        scope += " / " + filters[:135]
    if fmt == "xlsx":
        e = t["experiments"].merge(t["outlets"][["outlet", "arm"]])
        tests = []
        for k, g in e[e.campaign.isin(f.campaign)].groupby("campaign"):
            v = experiment(g)
            tests.append(
                dict(
                    campaign=k,
                    **{
                        j: str(x) if isinstance(x, list) else x
                        for j, x in v.items()
                        if j not in ["control", "treatment"]
                    },
                )
            )
        sheets = {
            "Executive Summary": aggregate(f).drop(columns="index"),
            "Campaign Performance": f,
            "Financial Reconciliation": f[
                "campaign gross concession net cogs actualContribution baseContribution expenses cannibalisation dip profit".split()
            ],
            "Trade Spend": t["trade_spend"][t["trade_spend"].campaign.isin(f.campaign)],
            "Promotional Uplift": aggregate(f, "month"),
            "Price Elasticity": pd.DataFrame(
                [
                    {
                        k: str(v) if isinstance(v, list) else v
                        for k, v in elasticity(f).items()
                    }
                ]
            ),
            "Cannibalisation": f[
                "campaign sku related displaced cannibalisation displacementRate".split()
            ],
            "Post-Promotion Impact": f[
                "campaign post expectedPost forward dip gain".split()
            ],
            "Channel Performance": ch,
            "Mechanisms": m,
            "Retailer Incentives": f[f.method == methods[0]],
            "Experiment Results": pd.DataFrame(tests),
            "Budget Allocation": a,
            "Strategy feasibility": comp,
            "Scenario Comparison": b,
            "Assumptions": pd.DataFrame(
                {
                    "Context": [
                        "Dataset",
                        "Filters",
                        "Optimization",
                        "Status",
                        "Selected scenarios",
                        "Page results",
                        "ROI",
                    ],
                    "Value": [
                        scope,
                        settings,
                        json.dumps(conf),
                        p["status"],
                        json.dumps(body.get("assumptions")),
                        json.dumps(body.get("context"))[:32000],
                        "Profit divided by concessions plus separate costs",
                    ],
                }
            ),
        }
        for k, v in body.get("context", {}).items():
            if k == "forecast" and "projection" in v:
                sheets["Forecast"] = pd.DataFrame(v["projection"])
                sheets["Model comparison"] = pd.DataFrame(v["metrics"])
            if k == "elasticity" and "curve" in v:
                sheets["Price simulation"] = pd.DataFrame(v["curve"])
            if k == "incentive":
                sheets["Incentive design"] = pd.DataFrame(
                    [v["config"], v["best"] or {}]
                )
        sheets["Data Dictionary"] = pd.DataFrame(
            {
                "Field": f.columns,
                "Definition": [
                    {
                        "profit": "Incremental contribution less expenses, substitution and post losses",
                        "units": "Actual less expected sales",
                        "spend": "Concessions plus expenses",
                        "baseline": "Expected units absent promotion",
                    }.get(k, k)
                    for k in f
                ],
            }
        )
        with pd.ExcelWriter(
            buf,
            engine="xlsxwriter",
            engine_kwargs={
                "options": {"strings_to_formulas": False, "strings_to_urls": False}
            },
        ) as w:
            wb = w.book
            header = wb.add_format(
                dict(bg_color="#174577", font_color="white", bold=True)
            )
            title = wb.add_format(dict(font_color="#0071E3", bold=True, font_size=16))
            cash = wb.add_format({"num_format": '"৳"#,##0.00;[Red]("৳"#,##0.00)'})
            percent = wb.add_format({"num_format": "0.00%"})
            number = wb.add_format({"num_format": "#,##0.00"})
            for name, df in sheets.items():
                if df.empty:
                    df = pd.DataFrame(
                        {
                            "Availability": [
                                p.get(
                                    "reason",
                                    "No matching records or selected scenarios",
                                )
                            ]
                        }
                    )
                df.to_excel(w, index=False, sheet_name=name, startrow=3, header=False)
                ws = w.sheets[name]
                ws.freeze_panes(3, 1)
                ws.write(0, 0, "PromoPilot    /    " + name, title)
                ws.write(1, 0, scope)
                ws.set_row(0, 28)
                ws.set_row(2, 23)
                ws.autofilter(2, 0, len(df) + 2, len(df.columns) - 1)
                for j, k in enumerate(df.columns):
                    ws.write(2, j, k, header)
                    style = (
                        percent
                        if k
                        in "discount rate roi margin safety utilization uplift requiredUplift sustained winRate displacementRate intensity".split()
                        else cash
                        if k
                        in "spend gross net expenses contribution revenue profit cogs planned cannibalisation dip concession amount baseContribution actualContribution price realized cost variable fixed variance".split()
                        else number
                        if df[k].dtype.kind == "f"
                        else None
                    )
                    ws.set_column(
                        j,
                        j,
                        48
                        if k
                        in ["name", "product", "Value", "Definition", "Availability"]
                        else 22,
                        style,
                    )
                    if k in ["profit", "roi"]:
                        ws.conditional_format(
                            3,
                            j,
                            len(df) + 2,
                            j,
                            {
                                "type": "cell",
                                "criteria": "<",
                                "value": 0,
                                "format": wb.add_format({"font_color": "#C9342C"}),
                            },
                        )
                if name == "Financial Reconciliation":
                    ws.write(2, 11, "Profit check", header)
                    ws.set_column(11, 11, 22, cash)
                    for i, v in enumerate(df.profit, 4):
                        ws.write_formula(
                            i - 1, 11, f"=F{i}-G{i}-H{i}-I{i}-J{i}", cash, v
                        )
            chart = wb.add_chart({"type": "bar"})
            j = m.columns.get_loc("profit")
            chart.add_series(
                dict(
                    categories=["Mechanisms", 3, 0, len(m) + 2, 0],
                    values=["Mechanisms", 3, j, len(m) + 2, j],
                    fill={"color": "#0071E3"},
                )
            )
            chart.set_title({"name": "Incremental profit by mechanism · BDT"})
            chart.set_legend({"none": True})
            w.sheets["Executive Summary"].insert_chart("B7", chart)
        return buf.getvalue()

    def data(df, k, v):
        return [(str(x[k]), float(x[v])) for _, x in df.iterrows()]

    act = (
        data(a.groupby("method", as_index=False).spend.sum(), "method", "spend")
        if r
        else []
    )
    sections = [
        (
            "PromoPilot",
            scope
            + "   /   Aurevia Consumer Products, Bangladesh. Trade Promotion Effectiveness & Budget Optimization Engine. Make every promotional investment count.",
            [],
        ),
        (
            f"Trade investment returned {pct(s.roi)}",
            f"Incremental revenue reached {bdt(s.revenue)}. Incremental profit was {bdt(s.profit)} after separate costs and estimated portfolio losses.",
            [
                ("Investment", s.spend),
                ("Incremental revenue", s.revenue),
                ("Incremental profit", s.profit),
            ],
        ),
        (
            "Where should the next taka go?",
            f"Compare expected returns within {bdt(conf.get('budget', 1e7))}. Historical utilization reached {pct(s.utilization)} of planned investment.",
            data(m, "method", "spend"),
        ),
        (
            str(m.iloc[0].method) + " led on profit",
            f"Promoted sales exceeded the baseline by {s.units:,.0f} units."
            if s.units >= 0
            else f"Promoted sales missed baseline by {-s.units:,.0f} units.",
            data(m, "method", "profit"),
        ),
        (
            "Price concessions are included in net sales",
            f"Gross sales of {bdt(s.gross)} less concessions of {bdt(s.concession)} yielded net sales of {bdt(s.net)}.",
            [
                ("Extra contribution", s.contribution),
                ("Separate costs", -s.expenses),
                ("Profit", s.profit),
            ],
        ),
        (
            "Portfolio losses change the return",
            f"Attribution assumption {c.get('weight', 0.5):.0%}. Post window up to {c.get('window', 14)} days. Unrelated demand changes can affect both estimates.",
            [("Substitution", s.cannibalisation), ("Post-period dip", s.dip)],
        ),
        (
            "Channel mix affects profitability",
            "Compare channel profit alongside brand and offer composition before changing coverage.",
            data(ch, "channel", "profit"),
        ),
        (
            "Funding follows marginal response",
            f"Objective {p.get('objective', 'unavailable')}. Solver status {p['status']}. Funding tranches assume diminishing gains. Limits include "
            + ", ".join(p.get("active", []))[:160]
            + ".",
            [],
        ),
        (
            "Recommended spend by mechanism" if r else "No feasible recommendation",
            f"Forecast investment {bdt(r['spend'])}. Unallocated {bdt(r['unallocated'])}."
            if r
            else p.get("reason", "Review constraints.")[:200],
            act,
        ),
        (
            "Compare projected strategy profits",
            "Saved scenarios retain their own scope. Excluded infeasible benchmark allocations."
            if len(b)
            else "Feasible comparison strategies under common response assumptions.",
            data(b, "strategy", "profit")
            if len(b)
            else data(comp[comp.feasible], "strategy", "profit")
            if len(comp)
            else [],
        ),
        (
            "Estimated impact of the selected objective",
            f"Projected incremental profit {bdt(r['profit'])} and ROI {pct(r['roi'])}. Test at a smaller scale before rollout."
            if r
            else "Revisit eligibility and funding limits before implementation.",
            [("Incremental revenue", r["revenue"]), ("Incremental profit", r["profit"])]
            if r
            else [],
        ),
        (
            "Validate the response before scaling",
            "Pilot the best eligible offers with matched controls. Investment includes price concessions and campaign costs. Historical associations cannot establish causality. "
            + (
                "Pre-period benchmark."
                if c.get("benchmark")
                else "Matched control trend."
            ),
            [],
        ),
    ]
    if fmt == "pdf":
        pdf = canvas.Canvas(buf, pagesize=(820, 610))
        pdf.setTitle("PromoPilot | Commercial review")
        for i in range(0, 12, 2):
            pdf.setFillColor("#0071E3")
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(42, 570, "PROMOPILOT     /     COMMERCIAL REVIEW")
            pdf.setFont("Bengali", 13)
            pdf.drawString(750, 570, "৳")
            for j, (title, desc, values) in enumerate(sections[i : i + 2]):
                y = 521 - j * 247
                pdf.setFillColor("#1D1D1F")
                pdf.setFont("Helvetica-Bold", 21)
                pdf.drawString(42, y, title[:65])
                pdf.setFont("Helvetica", 12)
                for l, line in enumerate(
                    textwrap.wrap(desc.replace("·", "-"), 110)[:4]
                ):
                    pdf.drawString(42, y - 24 - l * 16, line)
                scale = max([abs(x[1]) for x in values] + [1])
                for l, (name, v) in enumerate(values):
                    z = y - 93 - 24 * l
                    pdf.setFillColor("#41414A")
                    pdf.drawString(42, z, name[:25])
                    pdf.drawRightString(770, z, bdt(v))
                    pdf.setFillColor("#0071e3" if v >= 0 else "#c9342c")
                    pdf.rect(395, z - 1, 194 * v / scale, 10, fill=1, stroke=0)
            pdf.setFont("Helvetica", 9)
            pdf.setFillColor("#626268")
            pdf.drawString(42, 24, scope[:140])
            pdf.drawRightString(772, 24, str(i // 2 + 1) + " / 6")
            pdf.showPage()
        pdf.save()
    elif fmt == "pptx":
        ppt = Presentation()
        ppt.slide_width = Inches(13.333)
        ppt.slide_height = Inches(7.5)
        for i, (title, desc, values) in enumerate(sections):
            slide = ppt.slides.add_slide(ppt.slide_layouts[6])

            def text(y, string, size, color, bold=False):
                tf = slide.shapes.add_textbox(
                    Inches(0.78), Inches(y), Inches(11.8), Inches(1.6)
                ).text_frame
                tf.word_wrap = True
                q = tf.paragraphs[0]
                q.text = string
                q.font.size = Pt(size)
                q.font.name = "Calibri"
                q.font.bold = bold
                q.font.color.rgb = RGBColor.from_string(color)

            text(
                0.35,
                "PROMOPILOT    /    BANGLADESH     •     BDT  ৳",
                13,
                "0071E3",
                True,
            )
            text(1 if i else 2, title, 30 if i else 54, "1D1D1F", True)
            text(1.94 if i else 3.4, desc, 17 if values else 21, "454550")
            text(6.84, scope[:92] + "      /      " + str(i + 1), 11, "626268")
            if values:
                chartdata = CategoryChartData()
                chartdata.categories = [v[0][:26] for v in values]
                chartdata.add_series(
                    "BDT", [v[1] for v in values], number_format="#,##0"
                )
                chart = slide.shapes.add_chart(
                    XL_CHART_TYPE.BAR_CLUSTERED,
                    Inches(0.85),
                    Inches(3.28),
                    Inches(11.4),
                    Inches(3.18),
                    chartdata,
                ).chart
                chart.has_legend = False
                chart.value_axis.tick_labels.font.size = Pt(11)
                chart.category_axis.tick_labels.font.size = Pt(12)
                fill = chart.series[0].format.fill
                fill.solid()
                fill.fore_color.rgb = RGBColor.from_string("0071E3")
        ppt.save(buf)
    else:
        raise ValueError("Unsupported report type")
    return buf.getvalue()
