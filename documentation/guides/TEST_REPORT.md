# Verification record

## Environment and results

The application was exercised on macOS arm64 with Python 3.14.8. A separate empty virtual environment installed requirements.txt and ran the suite. The macOS startup script launched the local server. The Windows and Linux launch paths are supplied but were not executed on those operating systems.

- **85 pytest cases passed in 28.90 seconds** with 38 of 38 executable statements in finance.py covered. This is financial-module statement coverage, not whole-project coverage. Run python -m pytest -q -s --cov=finance --cov-report=term-missing.
- **Playwright Chromium journey passed** with no captured page errors or HTTP errors. A temporary SQLite database isolated the scenario and import operations. Run python tests/browser.py.
- The browser exercised all 11 pages, brand filtering and reset, all three numbering formats, offline analyst selection, a campaign drawer, forecast, pricing slider and substitution tab, retailer changes, independent, paired and proportion controls, all five solver goals, two saved strategies, reload, all three downloads, a rejected workbook, confirmed replacement and demo restoration.
- Desktop screenshots were inspected and saved in screenshots. The overview was also inspected at 390 pixels. A browser sweep of all 11 pages at 390, 768, 1280, 1536, 1920 and 2560 pixels found no document-width overflow. Analytical tables can scroll inside their panels.

## Numerical references

|Case|Verified result|
|---|---|
|Profitable offer|Net 135,000, investment 17,000, profit 3,000, ROI 17.6471%, break-even 1,400|
|Growth with loss|Net 110,500, investment 21,500, profit −9,500, ROI −44.1860%, break-even 1,680|
|Substitution|150 units, 30%, 4,500 lost, final −1,500|
|Post dip|200 units, 5,000 lost, final 2,500|
|Divisible LP|40,000 / 50,000 / 10,000, profit 37,000|
|Independent means|Difference 2, two-sided p ≈ 0.080516, 95% interval about −0.306 to 4.306|

A separate small binary program was compared with exhaustive enumeration. Tests cover activation costs, minimums, cap and ROI restrictions, zero budgets, infeasible funding, negative returns, decreasing marginal returns, audience exclusivity and stock caps. The five default 2026 programs returned optimal solver status. The historical, equal and default manual comparators passed feasibility checks.

## Data, forecast and reports

Full generation produced 1,290,600 records, 14,400 outlets, 720 campaigns, 150 SKUs, 15 brands and 64 districts across 8 divisions. The seven-table compressed bulk pair passed validation. All template, business-case, valid and edge inputs passed their expected import checks. All 12 deliberate defects were rejected. An additional formula workbook was blocked. Workbook-driven checks read independent references from folder 06.

With the default matched target, chronological validation selected ridge. The May–December 2026 holdout MAE was 0.1222 uplift units, compared with 0.1351 for the training mean. RMSE was 0.1615, WAPE 48.1% and mean signed bias +0.0112. The validation residual radius was about 27.7 percentage points. This substantial uncertainty warrants piloting.

Export integration tests reopened a Velora-filtered workbook using openpyxl, a six-page report using pypdf and a twelve-slide presentation using python-pptx. They checked spend, a cached reconciliation formula result, PDF profit text and a native slide chart value against API results. A PDF page was rendered and reviewed. The deck was checked structurally, without a desktop Microsoft Office rendering pass.

## Local timings and limits

An isolated run from a cold frame cache took 0.76 s to load and evaluate the panel. Three cached Velora view requests in the final test run took 44, 40 and 40 ms in the Flask test client. Five local solver calls on the default scope in an earlier performance run took about 0.07–0.15 s each. These are illustrative single-machine observations, not latency guarantees. Solver runs with extra binary limits can reach the eight-second limit. CPU and memory usage during concurrent large uploads were not load-tested.

No remote AI credentials were supplied. Offline answers and the provider opt-in path in code are available. An actual external response was not tested. Commercial results are simulated. Review the explicit loss attribution, portfolio response assumptions and single-panel schema in METHODOLOGY.md before using imported data.
