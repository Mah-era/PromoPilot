# PromoPilot architecture

A loopback Flask server serves a dependency-light, native browser interface with local Apache ECharts for responsive charts and Lucide icons. Python keeps validation, estimation, optimization and exports in one process. NumPy and pandas handle vectorized transactions, Parquet stores compressed facts, and SQLite stores the selected dataset and saved plans. Campaign-level summaries are cached for filtering. No cloud database is necessary.

The pipeline runs from seeded matched outlet panels or validated spreadsheets to one campaign grain, then to a shared financial engine. Statsmodels provides regression and power analysis, scikit-learn handles time splits and predictive estimation, and SciPy HiGHS handles discrete activation and continuous investment. Reports consume the same computed records. An optional server-side language model routes requests to verified analytical statements, with local deterministic reasoning available offline.

## Runtime and data flow

1. generate.py builds products, territories, campaign assignments, sales panels, experiment observations and ledger entries. imports.py processes workbook or CSV previews and cross-table checks. Confirming a preview moves a SQLite pointer inside a transaction. Demo files remain separate.
2. engine.py reduces transactions to campaign, assignment, product role and relative day. This grain supports changing windows without repeating the outlet join. The process caches three datasets, ten evaluated frames and six fitted model configurations by immutable path and assumptions. Restart after replacing a dataset directly.
3. finance.py calculates contribution bridges and grouped ratios. models.py handles forecasting, log regression, power, experiments and retailer response. optimize.py constructs a sparse mixed integer model. app.py applies campaign filters once and shares output with the browser, the analyst and reports.py.
4. static/app.js handles navigation, state, table paging, filtering and plots. pages.js and decisions.js bind controls to results. Native fetch requests keep solver work off the browser thread. Local storage holds display settings and filters. Scenario bodies carry the filters, solver configuration and calculated plan for each dataset.
5. SQLite has no remote service or account boundary. State is shared between browser tabs. Use one local operator at a time. The app loads the full sales frame during cold reduction. The large compressed CSV is a regression fixture for the same path.

## Boundary provenance

The simplified ADM1 and ADM2 datasets come from the Bangladesh Bureau of Statistics and OCHA ROAP through [geoBoundaries ADM1](https://www.geoboundaries.org/api/current/gbOpen/BGD/ADM1/) and [ADM2](https://www.geoboundaries.org/api/current/gbOpen/BGD/ADM2/), 2020 geometry under [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/). Snapshot 64c2d8ecd0fe8481558ab931dbeeb8a5f74353ee79406e3b10576d22fb4e03ed. The included map normalizes English spellings, assigns each district to the division of greatest polygon overlap and simplifies geometry by 0.005 degrees for small screens. To reproduce, save the simplifiedGeometryGeoJSON responses as /tmp/bd1 and /tmp/bd2, then run python documentation/geometry.py. The output counts are Barishal 6, Chattogram 11, Dhaka 13, Khulna 10, Mymensingh 4, Rajshahi 8, Rangpur 8 and Sylhet 4.

The documentation directory includes the local ECharts, zrender, Lucide and Noto license notices. The Noto Sans Bengali font subset supplies the PDF taka glyph.
