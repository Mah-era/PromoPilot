# PromoPilot project report

**Trade Promotion Effectiveness & Budget Optimization Engine**

Aurevia Consumer Products · Bangladesh · Commercial analytics and decision support

Independent analytical prototype using simulated FMCG data. All company and brand identities are fictional. This report documents the implementation, features, methods, controls and limitations. It excludes worked demonstration calculations. For installation, screen-by-screen instructions and the complete directory inventory, use the [README and user manual](README.md).

## Reading guide

| Section | Main question |
|---|---|
| [1. Commercial purpose](#1-commercial-purpose) | What decision does the product support? |
| [2. Feature catalogue](#2-feature-catalogue) | What does each of the eleven pages do? |
| [3. Shared behavior](#3-shared-behavior) | Which controls change the analytical scope? |
| [4. Data design](#4-data-design) | What is recorded, generated, joined and validated? |
| [5. Analytical methods](#5-analytical-methods) | How are financial estimates, statistical evidence and funding objectives constructed? |
| [6. Decision controls](#6-decision-controls) | How are feasibility, comparisons and saved scenarios handled? |
| [7. Software architecture](#7-software-architecture) | Which components own each decision and data transformation? |
| [8. Analyst and reporting](#8-analyst-and-reporting) | What information is communicated, stored or sent outside the application? |
| [9. Quality assurance](#9-quality-assurance) | What has been tested and what remains uncertain? |
| [10. Operational boundaries](#10-operational-boundaries) | When should management require additional evidence? |
| [Appendix A. Field definitions](#appendix-a-field-definitions) | What belongs in each table? |
| [Appendix B. Technical references](#appendix-b-technical-references) | Where can a reviewer verify implementation details? |

## 1. Commercial purpose

### Decision statement

Trade investment competes for a limited budget. A discount reduces the price collected on the promoted volume, including units customers would have bought anyway. An incentive can reward sales that would have happened without it. An attractive event can draw purchases away from a related product or bring forward a later purchase. Each effect changes the return to the manufacturer.

PromoPilot connects three stages of that decision. A commercial team can reconstruct what happened, estimate what would have happened without the offer, and compare a proposed mix of investments under common assumptions. The team chooses its objective before solving. Each recommendation carries a defined scope, a set of constraints and a financial interpretation.

### Intended readers and responsibilities

| Role | Decision supported | Evidence to review |
|---|---|---|
| Commercial director | Choose a strategic priority and authorize a pilot | Portfolio return, alternatives, unallocated funding, downside sensitivity |
| Trade marketing manager | Select mechanisms and campaign terms | Historical performance, margin erosion, payout design, campaign detail |
| Revenue growth manager | Review price architecture and product substitution | Relative price response, compatible products, displacement, required uplift |
| Channel or customer manager | Compare retail formats and retailer participation | Normalized performance, offer mix, expected qualification and reward cost |
| Finance partner | Reconcile investment to commercial results | Pricing concessions, separate postings, unit cost, baseline and loss assumptions |
| Research or insights lead | Decide whether evidence supports expansion | Assignment unit, controls, effect intervals, power and forecast error |
| Analyst or engineer | Maintain a reproducible calculation path | Data lineage, source schema, analytical modules, tests and report consistency |

### Evidence classes

| Evidence | Origin | Interpretation |
|---|---|---|
| Simulated history | Seeded transaction and master tables | Reproducible fictional observations for development and evaluation |
| Uploaded history | Validated workbook or related CSV set | User-supplied records whose provenance and completeness remain the user's responsibility |
| Counterfactual | Historical treatment and control observations | Estimated demand without a promotion |
| Attributed loss | Counterfactual shortfall and selected attribution fraction | Conditional estimate of displaced or accelerated purchases |
| Forecast | Trained uplift estimator and repeat-offer assumptions | Prospective demand, sales and profit under selected terms |
| Optimization | Eligible opportunities, assumed response curves and mathematical constraints | Best available plan for the modeled objective within solver tolerance |
| Saved scenario | Captured scope, settings and solver response | Historical decision snapshot retained for comparison |
| Analyst statement | Calculated evidence selected locally or by an optional provider | Explanation of available evidence with no independent financial authority |

### Scope

The product covers ROI, baseline measurement, incremental sales, forecasting, elasticity, cannibalisation, post-event demand, retailer design, spend control, channel analysis, break-even, experimentation, allocation, scenario comparison, interpretation and file exchange. Stock is an input to promotional clearance. It does not create a warehouse-management workflow. Similarly, outlet records identify exposure and assignment. They do not create a salesforce or customer-management system.

The prototype is designed for a local operator. It contains no account system, organizational permission model, billing service, approval workflow, retailer communication service or automated purchasing function. A saved allocation is a recommendation. Execution and financial authorization remain outside the application.

## 2. Feature catalogue

The navigation contains one overview, five analytical pages, four decision pages and one data workspace. The analyst and report controls are available in context. Each entry below describes its input, output and appropriate use. The linked screenshots document the interface layout.

### 01 Executive Overview

[Interface](screenshots/00.png) · [Operating instructions](README.md#01-executive-overview)

**Purpose.** Establish whether promotional investment is delivering profitable growth and identify where the commercial review should begin.

- The source and period header identifies the dataset, selected campaign count and comparison context.
- The summary groups incremental profit, promotion ROI, trade spend and incremental revenue. The sales chart carries the uplift comparison, and the spend breakdown carries budget utilization. Comparison annotations distinguish monetary growth from percentage-point movement. Sparklines provide within-period context where more than one month is present.
- The sales trend switches between promoted units and net revenue. The corresponding baseline changes with the selected measure.
- The horizontal bars show investment share by mechanism. Selecting one filters the portfolio. The mechanism table adds incremental revenue, profit and return to prevent investment share from being mistaken for effectiveness.
- A district map represents incremental profit. District selection narrows the portfolio. The map distinguishes loss, positive return and missing observations.
- The contribution bridge shows how separate costs and assigned losses affect incremental profit. The investment scatter plot exposes high-spend outliers.
- The ranking combines five high-profit and five low-profit offers when enough records exist. The insight panel links managers to a relevant campaign and a mechanism-level finding.

**Review discipline.** Inspect both absolute profit and ROI. A high ratio on a small placement may have limited portfolio impact. A deterioration in percentage change from an already negative base is easier to explain using the underlying monetary amounts.

### 02 Promotion Performance

[Interface](screenshots/01.png) · [Operating instructions](README.md#02-promotion-performance)

**Purpose.** Trace a portfolio result to individual campaigns and identify the financial reason for success or failure.

A ranked profit chart separates losses below zero from profitable campaigns above zero. The searchable table supports campaign identity, mechanism, state, brand, channel, investment, incremental sales, profit, ROI, observed uplift and required uplift. The initial ordering brings low-profit offers to attention. The profitability matrix groups the direction of revenue and profit changes. A scatter point or campaign row opens the same detail view.

| Drawer element | Function | Interpretation |
|---|---|---|
| Campaign metadata | Identifies dates, retail format, product, pack and offer | Establish the comparison unit before reading the numbers |
| Outcome cards | Shows revenue change, profit change, return and uplift | Separate sales movement from financial value |
| Contribution bridge | Reconciles gross sales, concessions, net sales, costs, contribution and external losses | Verify that discounts have entered net revenue only once |
| Break-even panel | Compares observed and required volume, incremental requirement, safety margin and revenue | Identify whether the offer could recover costs at its current margin |
| Profit curve | Changes volume while holding promotional economics and external losses fixed | Shows the local volume threshold under a linear payoff |
| Demand panel | Displays pre, event, expected post, actual post, positive differences, substitution and net uplift | Identify whether the initial change may be temporary |
| Ledger | Isolates expenditure entries by campaign ID | Confirm attribution and cost classification |
| Focus and analyst controls | Carry the campaign into demand investigation or a focused explanation | Avoid mixing the selected offer with unrelated portfolio results |

### 03 Demand & Uplift

[Interface](screenshots/02.png) · [Operating instructions](README.md#03-demand--uplift)

**Purpose.** Distinguish observed purchases from estimated incremental demand and assess repeat-offer risk.

The monthly view compares baseline, actual and incremental units. The event view aligns dates relative to launch, highlights the offer duration and displays untreated demand adjusted for the pre-period relationship. The follow-up window is configurable. The counterfactual table includes the pre-period benchmark, selected estimate, approximate uncertainty, observed follow-up days, actual follow-up units and estimated losses.

The forecasting panel uses discount, duration and horizon inputs. A repeat scenario applies to the filtered portfolio. The fit and validation use the dataset chronology. The panel displays projected baseline, units, lower and upper bounds, uplift, net revenue and incremental profit. The model comparison includes validation performance, held-out errors, training and test dates and permutation-based driver rankings.

**Important distinction.** Changing the daily campaign selector only changes the event chart. A global campaign filter changes the forecast population. The repeat horizon begins after the dataset's latest campaign month, even when the displayed campaign selection ends earlier.

### 04 Pricing & Cannibalisation

[Interface](screenshots/03.png) · [Operating instructions](README.md#04-pricing--cannibalisation)

**Purpose.** Assess own-price response alongside the risk that demand transfers from another product.

**Price elasticity** estimates a controlled historical log-log relationship and displays a robust interval, classification and observation count. The interactive slider evaluates adjusted prices over a bounded range. The output compares base and simulated sales volume, net revenue, contribution, profit change and midpoint elasticity. Independent curves expose where volume and contribution move in different directions.

**Cannibalisation** joins the promoted product to its declared alternative. The table compares expected and actual related sales, attributed displacement, unit loss rate, lost contribution, immediate uplift and sustained uplift. A product relationship grid groups displaced units by promoted and affected SKU. The historical price regression can be unavailable on a small selection while related-product measurement remains possible.

**Limit.** The panel supports one declared substitute and collapses non-promoted product rows into one related bucket. It does not estimate a full cross-price elasticity system across the entire assortment.

### 05 Trade Spend

[Interface](screenshots/04.png) · [Operating instructions](README.md#05-trade-spend)

**Purpose.** Explain differences between approved campaign budgets and economic promotional investment.

The summary distinguishes planned expenditure, actual expenditure, remaining budget, variance and utilization. Monthly comparisons follow the campaign start date. Grouped tables attribute expenditure by mechanism, brand, channel and district. Campaign-level selection exposes the corresponding ledger postings and financial reconciliation.

The commercial cost categories are fixed expenses, variable payouts and price concessions. The first two affect separate expenditure. The price entry reconciles gross to net sales. Investment includes all three. This treatment allows finance to review the cost of a discount while retaining the correct contribution bridge.

**Limit.** This is an economic campaign review. A posting-date cash-flow report would require a separate time basis. The optimizer's available budget is also independent of the historical remaining balance.

### 06 Channel Intelligence

[Interface](screenshots/05.png) · [Operating instructions](README.md#06-channel-intelligence)

**Purpose.** Compare channel returns without losing sight of the underlying mix of offers.

The scorecard includes investment, incremental units, incremental revenue, incremental profit, ROI, uplift, estimated portfolio losses, proportion covering break-even and profit per campaign. The channel chart switches between ROI and incremental profit. The adjacent ranking orders channels by incremental profit and doubles as a filter. The mechanism-by-channel grid identifies the profit-leading mechanism in each represented channel. A brand-by-channel matrix identifies concentration in a particular assortment.

Multi-channel selection supports like-for-like reviews of a common product group or mechanism. The model does not fully adjust for selection into channel, coverage, outlet size or all commercial terms. Normalizing by campaign count helps interpret scale, but residual composition differences still matter.

### 07 Retailer Incentives

[Interface](screenshots/06.png) · [Operating instructions](README.md#07-retailer-incentives)

**Purpose.** Compare payment designs under a dedicated incentive budget.

The manager specifies the percentage reward, fixed award per qualifier, sales threshold, eligible retailer count, campaign duration, budget and payout basis. The response function combines an assumed saturation curve with the likelihood of meeting the threshold. The selected portfolio supplies reference demand, price and unit margin.

The current and recommended offers share a comparison table with expected participants, payout, volume, revenue, contribution, profit and ROI. The participation and profit curves mark the current and affordable profit-maximizing rates. The current option remains visible when over budget. A warning distinguishes an unaffordable choice from a feasible recommendation.

The search changes the rate while holding other design choices fixed. Switching between total eligible and incremental units changes the payout base. The response model does not separately estimate how retailers might react to the wording of those two contracts. The decision should therefore be checked with a pilot.

### 08 Experiment Analysis

[Interface](screenshots/07.png) · [Operating instructions](README.md#08-experiment-analysis)

**Purpose.** Separate a measured difference, uncertainty about that difference and the commercial value of acting on it.

The experiment selector links one campaign to its outlet observations. The test selector supports independent continuous outcomes, paired pre-event changes and trial proportions. Confidence levels, standardized target effect and comparison count determine the inferential and sample-planning outputs.

The results include arm means, absolute and relative differences, p-value, effect size, confidence interval, sorted outcomes, statistical significance, estimated power, minimum detectable effect and required sample size. A separate financial statement indicates whether the campaign covered its estimated costs. Insufficient observations and unusable variation produce warnings.

A statistically significant outcome can still destroy commercial value. A result that fails the significance threshold leaves uncertainty about the effect. The paired design captures common time effects as well as treatment changes. A randomized interpretation depends on the actual assignment protocol.

### 09 Budget Optimizer

[Interface](screenshots/08.png) · [Operating instructions](README.md#09-budget-optimizer)

**Purpose.** Allocate a finite investment across eligible offers and quantify the implications of selecting a different commercial objective.

The configuration panel combines global eligibility filters, a directly editable budget with a linked slider, one objective, optional group limits, commercial constraints, scenario assumptions and a manual share editor. Execution submits the current configuration to the local solver. The result area reports progress while the request is outstanding. It distinguishes solver success from a feasible incumbent or a failure to produce a usable plan.

The recommendation includes invested and unused funds, incremental profit, return, net volume and objective-specific output. The distribution chart and change table identify movements relative to historical shares. A group selector exposes mechanism, brand, category, division, district, channel, SKU and individual campaign views. Campaign-level outputs include marginal economics and a concise funded or unfunded classification.

The comparison table places historical, equal, manual and optimized strategies under common assumptions. It exposes feasibility, financial effects, reach, adoption, clearance and objective differences. Sensitivity shows what happens to a fixed plan if realized contribution differs from the reference. The manager can save the plan, inspect comparisons, invoke the analyst or export reports.

### 10 Scenario Lab

[Interface](screenshots/09.png) · [Operating instructions](README.md#10-scenario-lab)

**Purpose.** Preserve alternative decisions and distinguish the effect of a changed objective from the effect of changed assumptions.

Managers can create, save, copy, edit, rename, delete and compare strategies. Selecting Edit restores the saved scope and configuration. The editor supports recalculation after input changes and an explicit recalculation action. Relative assumptions can be returned to their reference values. An absolute override replaces a historical term within its applicable scope.

Up to four saved strategies can appear together. The financial comparison includes budget, spend, profit, ROI, volume, revenue, estimated losses and break-even response. Profit sensitivity curves use a common response axis. Expandable details show scope, reference settings, selected assumptions and a profit bridge. The highlighted leader is ranked on projected profit even when one strategy pursued a different primary objective.

A snapshot is attached to a dataset path. It retains the calculated allocation and its inputs. Re-evaluation after changing a dataset or the underlying model can produce a different plan. The library is not a version-controlled audit trail.

### 11 Data Workspace

[Interface](screenshots/10.png) · [Operating instructions](README.md#11-data-workspace)

**Purpose.** Identify the active input, examine its suitability and switch datasets deliberately.

The workspace exposes master counts, sales volume in records, campaign date coverage, source identity and availability messages. Seed controls generate a new simulated panel. Restoration reactivates the bundled dataset. The import area supports workbooks, related CSVs and the compressed sales plus master-data combination.

Preview reports table types, sample rows, error descriptions and counts. Column mapping supports revalidation. Errors block confirmation. A valid but incomplete panel may activate with a warning and leave campaign analytics unavailable. Downloadable templates and test cases support independent checking. Import history lists activated dataset labels.

## 3. Shared behavior

### Scope and lifecycle

| State | Owned by | Changes when | Downstream effect |
|---|---|---|---|
| Active dataset | SQLite pointer | Restore, generation or confirmed upload | Determines available masters, analytical history and scenario library |
| Current and comparison ranges | Browser filter object | Date settings are applied | Selects campaign starts independently for each period |
| Commercial dimensions | Global filters | Search selections, chart clicks or drill-down | Restricts portfolio, tables, analyst evidence and eligible planning candidates |
| Baseline, attribution and follow-up | Shared analytical configuration | User applies assumptions | Recomputes estimates, losses, return and downstream planning inputs |
| Local display preferences | Browser storage | Numbering preference changes | Alters formatting without changing amounts |
| Table search and columns | Local table state | Row search, sort or visibility choice | Affects that view and its CSV extract |
| Daily campaign, price adjustment or experiment | Page controls | User inspects an individual result | Changes the corresponding local calculation |
| Saved decision | SQLite scenario body | Explicit save, edit or copy | Preserves a result and scope independently of subsequent filter changes |

### Interaction and accessibility

The desktop workspace uses an expandable navigation rail, persistent header controls and a filter bar. The overview places the financial measures above a trend chart and a mechanism breakdown. Planning views pair editable assumptions with the recommendation and give the detailed allocation tables the full page width. Smaller screens stack analytical sections and allow table-level horizontal scrolling. The application uses locally served Geist typography, tabular financial figures, labelled controls, reduced-motion styling, chart tooltips and text alongside financial colors. Campaign rows can be activated by keyboard. These measures support usability without establishing formal accessibility conformance.

The heading uses [a local WebGL 2 shader](static/prism.js). A warped coordinate field bends several bands of spectral color into sharp edges and softer reflections. The 54-second ambient cycle runs independently of the analytics. Pointer position, travel and taps affect refraction inside the heading. Optimization increases the light response while a request is outstanding. The browser caps drawing resolution and adapts to slow frames. Rendering pauses when the document is hidden or the heading leaves the viewport. Reduced motion and missing WebGL support use a [static frame](static/prism.webp).

Figures are stored in base units. Compact amounts, international grouping and South Asian notation are presentation choices. Monetary changes, quantity changes, fractional returns and percentage-point changes have distinct meanings. Missing values should be distinguished from zero throughout review and export.

## 4. Data design

### Campaign panel and relationships

The fundamental observation is a daily outlet-product record. Transactions link to an outlet assignment, which identifies the campaign, control status, district and channel. The campaign identifies its promoted product and a designated related variant. The product master supplies standard price and variable cost. Ledger entries and experiment measurements are separate facts with different grains.

| Table | Records | Primary key | Fields in stored order |
| --- | ---: | ---: | ---: |
| products | 150 | sku | `sku`, `brandId`, `brand`, `category`, `product`, `variant`, `pack`, `price`, `cost`, `launch`, `status` |
| geography | 64 | districtId | `district`, `division`, `districtId`, `divisionId`, `urban` |
| sales | 1,290,600 | transaction | `transaction`, `date`, `outlet`, `sku`, `units`, `price`, `realized`, `cost`, `gross`, `net`, `exposure` |
| outlets | 14,400 | outlet | `outlet`, `districtId`, `channel`, `size`, `area`, `campaign`, `arm` |
| promotions | 720 | campaign | `campaign`, `name`, `sku`, `related`, `method`, `start`, `end`, `planned`, `discount`, `rate`, `fixed`, `variable`, `objective`, `state`, `stock`, `population`, `new`, `available` |
| trade_spend | 2,160 | entry | `entry`, `campaign`, `date`, `kind`, `amount` |
| experiments | 14,400 | campaign outlet | `campaign`, `outlet`, `pre`, `post`, `trial` |

The physical schema uses the campaign row and outlet assignment to encode eligibility. There is no separate many-to-many eligibility editor. This keeps the simulation auditable and limits imported panels to one campaign assignment per outlet identifier. The [field appendix](#appendix-a-field-definitions) defines the columns.

```mermaid
flowchart LR
    G[Geography] --> O[Outlet assignments]
    P[Products] --> C[Promotions]
    C --> O
    O --> S[Daily sales]
    P --> S
    C --> L[Spend ledger]
    O --> E[Experiment observations]
    S --> D[Daily treatment and control totals]
    D --> F[Campaign financial frame]
    L --> F
    F --> A[Portfolio views and reports]
    F --> M[Forecast and decision models]
    E --> T[Outlet statistical tests]
    M --> R[Saved scenarios]
```

### Product and territory coverage

The generator assigns ten pack or variant positions per brand across six categories. It covers trial sachets, smaller affordable packs, regular sizes, premium variants, multipacks and family sizes. The catalogue stores selling price, variable cost, launch date and lifecycle status. The launch-program eligibility flag is a separate modeling input. It should not be inferred from product age alone.

| Category | Fictional brands | Product family |
|---|---|---|
| Personal care | Velora, Dermelle, Fresvia | Wash |
| Hair care | Silkena, Rootiva | Shampoo |
| Home care | Purevia, Brightora, Cleansio | Cleaner |
| Food & beverages | Nutrelle, Savora, Leafora | Blend |
| Oral care | Dentiva, Mintelle | Toothpaste |
| Hygiene | Hygiora, Safelyn | Soap |

The district list below comes from the bundled geographic master. The [boundary provenance record](documentation/guides/ARCHITECTURE.md#boundary-provenance) identifies the source, license, simplification and overlap-based division assignment. Commercial characteristics such as urban concentration are simulated.

| Division | Districts | Included names |
| --- | ---: | ---: |
| Barishal | 6 | Barguna, Barishal, Bhola, Jhalokati, Patuakhali, Pirojpur |
| Chattogram | 11 | Bandarban, Brahmanbaria, Chandpur, Chattogram, Cox's Bazar, Cumilla, Feni, Khagrachhari, Lakshmipur, Noakhali, Rangamati |
| Dhaka | 13 | Dhaka, Faridpur, Gazipur, Gopalganj, Kishoreganj, Madaripur, Manikganj, Munshiganj, Narayanganj, Narsingdi, Rajbari, Shariatpur, Tangail |
| Khulna | 10 | Bagerhat, Chuadanga, Jashore, Jhenaidah, Khulna, Kushtia, Magura, Meherpur, Narail, Satkhira |
| Mymensingh | 4 | Jamalpur, Mymensingh, Netrakona, Sherpur |
| Rajshahi | 8 | Bogura, Chapainawabganj, Joypurhat, Naogaon, Natore, Pabna, Rajshahi, Sirajganj |
| Rangpur | 8 | Dinajpur, Gaibandha, Kurigram, Lalmonirhat, Nilphamari, Panchagarh, Rangpur, Thakurgaon |
| Sylhet | 4 | Habiganj, Moulvibazar, Sunamganj, Sylhet |

### Generation and behavioral dependencies

The seeded generator rotates promoted products and districts across the campaign calendar. Urban share changes the probability of the five retail channels. Channel, product price, brand position, outlet size, territory and elapsed time influence expected sales. Calendar adjustments introduce weekly, seasonal and approximate festival effects. There is no external feed of live sales, demographic statistics or festival dates.

| Mechanism | Simulated response mechanism | Economic treatment |
|---|---|---|
| Retailer incentives | Participation response saturates as the reward rate rises | A fixed component and a unit payout linked to regular price |
| Consumer discounts | A power response depends on reduction depth and product sensitivity | Realized price declines, with a separate fixed campaign cost |
| Visibility campaigns | Additional effort produces diminishing gains | Separately incurred fixed exposure expenditure |
| Product bundling | Effort changes demand alongside a modeled price reduction | Concession plus separate setup cost |
| Sampling campaigns | Trial-related activity increases demand with saturation | Fixed program expense and an observed trial indicator |

The intervention affects treated outlets during the live period. A related variant can lose volume. Treated demand can then fall below its normal path and gradually recover. Random variation applies to observed quantities. The training pipeline receives observable tables rather than hidden simulation response factors. This separation prevents a model from simply reading the generator's answer.

### Import control sequence

1. **Detect the file format.** The application reads named workbook sheets or identifies a CSV table by the largest header overlap with the canonical schemas. A gzip extension selects compressed CSV parsing.
2. **Inspect the container.** Workbook checks limit expanded content and reject detected worksheet formulas. Uploads should contain values only. Text and numeric validations remain necessary even when the workbook opens successfully.
3. **Map the columns.** Header normalization handles case, spaces and underscores where a canonical match exists. Explicit user mappings can override suggested names. Duplicate destination columns are invalid.
4. **Validate each table.** Checks cover required fields, nulls, primary keys, dates, nonnegative measures, positive list prices, bounded fractions, whole counts, category vocabularies and optional BDT currency.
5. **Validate relationships.** Check product, assignment, territory, campaign and exposure references. A complete panel must support treatment and control assignments, an eligible promoted product, compatible market grouping and pre-event information.
6. **Reconcile economics.** Daily gross and net records must match prices and volume within tolerance. The validator compares recorded discount, fixed posting, variable payout and price concession with campaign facts. A duplicated outlet-day-product is rejected even when transaction IDs differ.
7. **Stage the preview.** A successful preview writes a separate local dataset. No active pointer changes until confirmation. Diagnostic row numbers are limited to the first 50 matches for each condition. A structural error can block the entire batch.
8. **Activate deliberately.** Confirmation changes the active pointer in a SQLite transaction. Restoration switches to the bundled path. Neither operation automatically removes old preview folders.

A structurally valid upload does not establish commercial comparability. Analysts must review coverage, consistent cost definitions, missing zero-sales days, controls, overlapping audiences, substitute choice, historical eligibility and the accuracy of experiment assignment.

## 5. Analytical methods

The following reference describes the implemented calculation path. The historical evaluation, repeat forecast, retailer search and allocation solver answer different questions. Each uses its own decision horizon and assumptions. A forecast on the demand page does not automatically overwrite an optimizer response curve.

### Observation design

The default generator uses NumPy seed 73 and 20 campaigns starting in each month of 2024–26. Each offer has 20 distinct outlets, randomized evenly between treatment and control. A panel holds one promoted SKU and a paired variant at both sets of outlets for seven pre days, 7, 10 or 14 event days and up to 28 follow-up days. December 2026 is right-censored on December 31. The 1,290,600 daily records cover campaign panels, not all sales in the national business.

The model varies channel mix with urban concentration, size, price and distribution intensity. Brand and territory scale, pack affordability, 0.5% monthly linear growth, month and weekend effects and approximate festival windows shift expected sales. Ramadan uses the 30 days before approximate Eid dates on April 10, 2024, March 31, 2025 and March 20, 2026. A separate uplift covers five days either side. Campaign intensity, retailer response, price sensitivity, substitution, decaying forward buying and lognormal and Poisson noise produce heterogeneous outcomes. The generator discards latent response parameters. All geography characteristics apart from boundaries and names are assumptions.

### Counterfactuals

For matching product, market and arm, let T and C denote daily units aggregated over treatment and control outlets. The transparent benchmark multiplies mean pre-promotion T by observed event days. The primary estimator is a multiplicative two-group, two-period model with a stable proportional treatment-to-control ratio. Its counterfactual is T_pre × C_event / C_pre. Simultaneous controls carry calendar, growth, assortment and local conditions. Explicit zero days are needed for availability comparisons. Missing or zero control baselines fall back to the daily benchmark. The approximate 95% Poisson half-width is 1.96 times the matched estimate times sqrt(1/T_pre + 1/C_event + 1/C_pre). It ignores outlet dependence and overdispersion. Treat it as a diagnostic.

Incremental units are actual minus expected. Uplift divides that difference by baseline units. Related-product and post-period estimates use the same calculation on the matching panel. Positive related shortfalls times the attribution fraction are capped at positive immediate incremental units. Multiply by observed related unit contribution. Positive post shortfalls times attribution are valued at regular unit contribution. Track positive post differences separately and grant no extra profit credit. Default attribution is an illustrative 50% for the simulation and 100% for the controlled imported cases. Change it before interpreting observational uploads. Only observed days count. This design separates outlet cohorts and rejects duplicated outlet-day-SKU rows. It cannot decompose multiple simultaneous offers on the same outlet and unit.

### Financial bridge

- Gross equals actual units × standard price. Net equals actual units × realized price. The difference is the price concession.
- Actual contribution equals net less recorded variable product costs. Baseline contribution equals estimated units × (standard price − master unit cost). Incremental contribution is the difference.
- Separate expenses comprise fixed cost and posted variable payouts. Economic investment adds concessions. Profit equals incremental contribution less separate expenses and the two attributable contribution losses. Portfolio reconciliation sums each campaign once. Related and follow-up sales are excluded from the promoted event totals. This avoids subtracting the same loss twice.
- ROI equals summed profit divided by summed economic investment. Ratios with nonpositive denominators are unavailable. Efficiency is incremental revenue per invested taka. Intensity divides spend by net sales. Utilization divides actual by plan. Positive actual minus plan means overspend.
- Break-even volume is (baseline contribution + fixed costs + external losses) / (realized price − actual unit cost − variable payout per unit). The curve holds these rates and external losses constant. A nonpositive denominator gives no finite answer. Required uplift divides the gap from baseline by baseline. Safety divides actual less required by actual. Round required physical units up in execution. Nonlinear incentive rules are evaluated in their own grid search.
- Financial arithmetic uses vectorized double precision and posted BDT amounts to paisa precision. Statistical estimates can be fractional. Display rounding does not feed calculations. This is a planning tool and has no accounting posting facility.

### Demand and price

Uplift is the forecast target. At least 80 campaigns across ten months are required. One-hot features cover month, brand, channel, category and mechanism, with price, planned budget, duration, rate and discount known before launch. The first 40% and 60% of unique months train expanding folds, each predicting the next 20%. Validation MAE selects standardized ridge or a seeded random forest. Both are evaluated on the last 20% against the training mean. The selected training fit stays fixed. MAE averages absolute errors, RMSE takes the square root of mean squared error, bias averages prediction less observation and WAPE divides absolute errors by absolute actuals. Drivers use held-out permutation MAE. Training uses the entire dataset chronology even when the scenario filters a smaller mix.

A forecast repeats the filtered portfolio each future month with edited days and a common offered price reduction. It scales historical baseline per day by duration and assumed compound growth of 0.4% monthly. It retains separate fixed and unit costs and historical attributed losses. The shaded range applies the 90th percentile of absolute validation errors to each uplift, flooring demand at zero. It is an empirical stress range, with no guarantee of joint portfolio coverage.

The log-log regression uses log(actual / baseline) against log(realized / standard price), controlling for calendar month, channel, mechanism and incentive rate. It requires positive values, at least 15 campaigns, three relative prices and independent price variation. HC3 robust errors supply the 95% interval. Coefficients within 0.1 of −1 are near unit elastic. Check positive estimates and sparse cells before use. The simulator uses baseline × price ratio raised to the estimated coefficient, holding product costs constant and excluding other campaign effects. Arc elasticity compares midpoint percentage changes. Neither price nor uplift associations prove causality.

### Retail and experiments

Incentive design estimates daily sales per treated outlet from the selected panels. Interest is 1 − exp(−0.23 × effective percentage points), including the fixed amount as a fraction of base sales value. Expected qualified volume per outlet is base × (1 + 0.48 × interest). Qualification scales participation by min(1, expected volume / threshold). Participants receive a fixed amount plus the stated rate on total or incremental eligible sales. The highest profit among affordable quarter-point offers from 0% to 20% and the entered offer wins. The curve is an assumption, not a fitted causal response.

Continuous outcomes use one mean per assigned outlet, Welch independent tests and pooled-standard-deviation Cohen d. Paired analysis uses changes within treated outlets, which may include common time effects. Trial comparison uses a pooled proportion z-test, Newcombe interval and Cohen h. Small binary cells need caution. Bonferroni divides alpha by the supplied comparison count. Power, required size and minimum detectable standardized effect use a balanced t approximation, or paired t for changes. Required size targets 80% power, per arm for independent designs. A large p-value is inconclusive. Commercial assessment additionally checks campaign profit.

### Funding model

The latest 300 eligible observed offers at most form the candidate set. Exclude zero investment, zero baseline, disallowed discounts and excluded IDs. Each has a fixed SKU, market, channel, mechanism and duration. Overrides can change duration, rate, discount and cost. The solver does not search across alternative durations for a single offer. No synthetic ground truth is used.

For candidate i choose activation z in {0,1} and funding fractions x1, x2, x3 in [0,1]. Spend is activation cost × z plus the variable envelope times (x1+x2+x3)/3. Activation defaults to the smaller of 20% of fixed cost and 12% of observed investment. The cap starts at 150% of historical spend scaled by duration and adjusted for revised funding. Response tranches generate 62%, 38% and 18% of positive observed lift. Ordered fractions provide a concave envelope. Additional binary transitions enforce filling earlier tranches first when minimums, full spend or ratio limits are enabled. Minimum activation covers fixed cost and at least one taka of variable spend. Alternative economics are explicit stresses. Demand scales with duration ratio to power 0.65, exp(3 × discount change) for discounts or exp(5 × incentive change) for retailer offers and the user response factor.

The objective is one of five sums.

1. Profit uses promoted lift at standard margin less economic spend, related contribution loss and follow-up loss. Concessions reduce reported revenue and contribution and are included once in economic spend.
2. Volume uses nonnegative promoted lift net of displacement and forward buying.
3. Penetration uses expected additional households capped by cohort population. Assumed conversion per net unit is 35% in general trade, 29% modern, 12% wholesale, 48% online and 40% convenience. One active offer per district and channel prevents within-cell overlap. Distinct cells are assumed disjoint. This is modeled reach without observed household identities.
4. Adoption assigns 60% of projected reach to first purchases only on new-product eligible offers.
5. Clearance caps expected incremental units by slow stock.

Bounds cover total funding, optional full spend, dimensional minimums and maximums, availability, retailer counts, exclusivity and activation. ROI and incremental margin floors become linear differences of their numerators and threshold times the respective denominators. The solver permits a zero portfolio when no minimum is required. HiGHS uses an eight-second limit and 0.01% relative MIP tolerance. Interpret any incumbent with a time limit as approximate. Sensitivity varies gross incremental contribution while holding spend and external losses fixed.

Historical shares use candidate investment by mechanism. Equal shares divide the budget over represented mechanisms. Manual shares default to 20% each. Within mechanism the largest historical placement per audience represents that audience and funding follows historical proportions, dropping sub-minimum placements. Caps and all constraints are checked. Infeasible benchmarks are illustrative only. Enforcing manual shares in the solver instead optimizes placements within the chosen mix. No validation study has established that the assumed response tranches extrapolate to future promotions.

### Financial measure reference

| Field | Definition | Appropriate interpretation |
|---|---|---|
| `baseline` | Expected treated units in the event period | Counterfactual quantity under the selected method |
| `actual` | Observed promoted units in treated outlets during the event | Event volume before subtracting baseline |
| `units` | Actual less baseline | Gross incremental units in history. In planning, the units objective is net of modeled losses. |
| `baseRevenue` | Baseline units at standard unit price | Expected revenue before intervention |
| `revenue` | Realized net sales less baseline revenue | Incremental revenue, which can be negative even with unit growth |
| `contribution` | Actual contribution less baseline contribution | Change before separate campaign expense and attributed portfolio losses |
| `spend` | Separate costs plus price concessions | Economic trade investment used for ROI |
| `profit` | Contribution change after expenses and attributed losses | Incremental commercial result |
| `displacementRate` | Attributed related-unit loss over positive promoted incremental units | Proportion of gross extra units attributed to substitution |
| `sustained` | Gross extra units less displaced and forward-bought units, divided by baseline | Net uplift within the stated evaluation window |
| `margin` | Actual contribution divided by net sales | Historical realized margin. The optimizer floor uses incremental measures. |
| `costPerUnit` | Spend divided by positive incremental units | Price paid per unit acquired above the baseline |
| `efficiency` | Incremental revenue divided by spend | Revenue generated per invested taka |
| `intensity` | Spend divided by net sales | Share of realized sales devoted to trade investment |
| `winRate` | Count meeting required volume divided by campaign count | Share of selected campaigns covering the modeled threshold |
| `perCampaign` | Aggregate incremental profit divided by campaign count | Simple comparison of value per campaign, without adjustment for campaign size |

### Model assurance and interpretation

**Baseline sensitivity.** The matched estimator transfers contemporaneous control movements to the treatment group. It assumes an approximately stable proportional relationship. A control group's unrelated local shock can produce an implausible baseline. Compare the pre-period benchmark, treatment and control coverage and the daily path. The uncertainty term is a matched-count approximation. It should not be interpreted as the prediction interval of the forecast model or a formal uncertainty interval for the simple benchmark.

**Window sensitivity.** Extending the requested follow-up can change the observed shortfall and the number of panels with complete coverage. The model estimates the shortfall over the observed window as a whole. Positive days can offset weak days within that window. Review the observed-day field before ranking campaigns near the dataset boundary.

**Portfolio reconciliation.** The model first estimates each campaign on a distinct treated outlet panel. It then sums financial amounts and rebuilds ratios. A separate portfolio dataset that already contains substitute and follow-up contribution should not have those same campaign losses applied again. The bundled application does not infer shared observation ownership across multiple overlapping campaign IDs.

**Forecast information boundary.** The predictor uses planned commercial characteristics. Actual spend, actual event sales, realized uplift, later losses and latent response draws are absent from its predictor list. The uplift target itself depends on estimated baselines, so baseline error can become target noise. Chronological folds preserve the order of campaign start months. For uploaded campaigns that span long periods, verify outcome availability at each forecast origin. The implementation does not independently embargo unfinished outcomes across monthly split boundaries.

**Error definitions.** MAE retains the scale of fractional uplift. RMSE weights larger misses more heavily. Positive mean signed error indicates overprediction. WAPE can become unstable when the total absolute observed uplift is small. Comparing the selected model with the training-mean benchmark tests whether the added features improve prediction under the same holdout.

**Elasticity identification.** Relative price can be strongly associated with the type of promotion. The model checks the rank of the design matrix with and without log price. A broad sample is insufficient if changes in price cannot be separated from the controls. A confidence interval that includes zero requires caution even where a point estimate suggests elastic demand.

**Experimental planning.** The p-value pertains to the observed outcome difference. Reported planning power uses the entered target effect. The required sample calculation uses a balanced approximation for independent groups. For trial proportions, the reported effect is standardized and the power calculation is approximate. A reviewed binary-outcome sample design is appropriate before committing real field resources.

## 6. Decision controls

### Opportunity eligibility and response parameters

The solver draws its opportunities from historical campaigns in the current filter context. Eligibility is reduced by effective discount depth, manually excluded identifiers, positive historical investment and positive baseline. The result is sorted by start date and limited to the latest 300. An unrestricted three-year historical analysis can therefore contain more records than the subsequent opportunity set.

| Parameter | Implementation | Effect of an override |
|---|---|---|
| Budget | Nonnegative BDT ceiling | Becomes an equality for mandatory full spending |
| Duration | Historical event length | Common duration changes both the funding envelope and response potential |
| Consumer discount | Historical fractional concession on discount offers | Changes expected response, effective depth eligibility and the concession component |
| Retailer rate | Historical rate on retailer-incentive offers | Changes modeled response and funding requirement |
| Response | Multiplier of positive observed incremental volume | Scales expected gross gains before displacement and forward buying |
| Substitution | Multiplier of attributed displaced units | Changes net volume and related contribution losses |
| Post loss | Multiplier of attributed forward buying | Changes net volume and expected follow-up losses |
| Unit cost | Multiplier of historical unit manufacturing cost | Changes promoted contribution and post-period margin |
| Activation | Multiplier of reference setup expense | Changes the entry cost and available variable funding |
| Available units | Campaign input | Optional ceiling on modeled gross incremental units |
| Population and stock | Campaign inputs | Bound reach and eligible clearance respectively |

### Mathematical structure and feasibility

The objective coefficients describe the commercial value of activation and each funding segment. The same expenditure vector enters total, group and minimum-spend constraints. This gives each BDT amount one consistent place in the model. The sparse matrix formulation avoids building an unrestricted cross-product of every product, market, mechanism and duration.

| Constraint family | What the solver enforces | What an analyst should verify |
|---|---|---|
| Funding | Total investment stays within budget, or equals it when enabled | Sufficient eligible capacity exists to absorb a required full spend |
| Group limits | Selected method, brand, category, division, district, channel, SKU or campaign receives its specified lower and upper amounts | Overlapping limits on different dimensions can compete for the same cash |
| Eligibility | Excluded offers and those over the effective discount ceiling are removed | A rule targeting a removed group can make its minimum impossible |
| Activation | No variable funding without activation. A funded offer must cover its setup and minimum. | Entry costs can prevent use of a small residual budget |
| Return floor | Forecast profit must be at least the required fraction of investment | A zero portfolio can satisfy the linear inequality without defining ROI |
| Margin floor | Incremental contribution must cover the selected fraction of incremental revenue | A percentage interpretation requires a meaningful positive revenue denominator |
| Retailer cap | Activated treatment-outlet counts stay within the cap | This counts eligible assigned outlets rather than expected incentive participants |
| Audience overlap | At most one active offer in a given district and channel | An assumed audience cell can include distinct households and exclude cross-channel overlap |
| Explicit exclusivity | At most one chosen offer from the entered group | Use campaign identifiers that exist in the active selection |
| Manual enforcement | The five entered mechanism shares are converted to fixed funding amounts | A positive amount assigned to a missing mechanism cannot be satisfied |

The allocation variables are continuous within a segment. Activation and, where needed, segment transitions are binary. This supports divisible spend with fixed entry costs. It does not force expenditure into invoice-sized increments or require integer household predictions. Results should be translated into executable offer quantities and rechecked before a commercial commitment.

### What the solver reports

The solver status describes the mathematical program under the current inputs. An optimal result can still rely on weak commercial assumptions. A time-limited feasible incumbent should be accompanied by its gap. No usable incumbent means no executable recommendation. For a reported infeasibility, the application identifies relevant constraint families and solver diagnostics. It does not compute a formal minimal set of conflicting constraints.

Active limits are the named aggregate constraints included in the model. Binding limits are detected by closeness to a bound. Binding status does not estimate the monetary value of relaxing that bound. To learn the impact of a constraint, change it alone, re-solve and compare feasible plans under the same objective.

The campaign breakdown distinguishes funded placements, offers with negative initial marginal return and unfunded offers competing against other opportunities or limits. The marginal indicators describe the first and last funding segments before the activation charge. A positive initial marginal return need not recover the fixed cost.

### Strategy comparisons

| Strategy | Allocation rule | Principal caveat |
|---|---|---|
| Historical | Preserve observed investment proportions by mechanism on the proposed budget | Reconstructs a benchmark mix using eligible representatives rather than replaying all historical transactions |
| Equal | Divide funding evenly among represented mechanisms | Mechanisms differ in eligible capacity and audience overlap |
| Manual | Apply user-entered mechanism percentages | A share can exceed its feasible capacity. The comparison remains illustrative when infeasible. |
| Optimized | Choose placements and funding levels for the selected objective | The recommendation is conditional on the candidate set and response assumptions |

Comparators use the largest historical placement within an audience cell, then distribute funding proportionally within mechanism and remove placements below minimum viability. The application checks the resulting investment against limits. It flags a comparator that cannot deploy its target budget. An infeasible reference should not be represented as an actionable alternative. Improvement is measured in primary-objective units. Profit delta is a separate monetary comparison.

### Sensitivity and scenario persistence

The sensitivity curve varies gross incremental contribution from 0% through 160% of its reference in 10-point steps. It holds investment, substitution loss and post-period loss fixed. This isolates the response assumption for an existing allocation. Changing the response control in the editor and running the solver again instead allows the allocation itself to change.

A scenario contains its name, dataset path, saved filters, solver configuration and complete plan. The plan includes recommended opportunities, comparison rows, reported limits, status, gap and sensitivity points. Copies preserve the original inputs until edited. Saved settings are independent of the current table search and browser display mode.

Before comparing plans, check the following in order.

1. **Population.** Confirm compatible products, campaigns, channels and territories.
2. **Horizon.** Check event duration, campaign start selection and follow-up coverage.
3. **Economic basis.** Align loss attribution, cost, discount and response assumptions.
4. **Feasibility.** Check funding, activation, stock, availability, retailer and exclusivity requirements.
5. **Priority.** Identify whether management values profit, unit movement, household reach, adoption or clearance.
6. **Uncertainty.** Record assumptions that would reverse the ranking and describe how to test them.

## 7. Software architecture

### Component ownership

| Layer | Files | Responsibilities |
|---|---|---|
| Startup | [start.sh](start.sh), [start.bat](start.bat), [launch.py](launch.py) | Isolated installation, local startup, optional browser opening and creation of a missing demo directory |
| Application service | [app.py](app.py) | JSON requests, active dataset selection, filters, scenarios, analyst routing and binary report responses |
| Data generation | [generate.py](generate.py) | Seeded commercial simulation, master relationships and Parquet output |
| Import | [imports.py](imports.py) | Parsing, mapping, validation and financial cross-checks |
| Analytical preparation | [engine.py](engine.py) | Daily aggregation, relative dates, baseline estimation, displacement, follow-up and caching |
| Financial calculations | [finance.py](finance.py) | Revenue bridge, profit, economic investment, break-even and grouped ratios |
| Applied models | [models.py](models.py) | Prediction, validation, price regression, statistical tests and incentive search |
| Optimization | [optimize.py](optimize.py) | Opportunity preparation, marginal response, integrality, constraints, solver execution and comparisons |
| Reporting | [reports.py](reports.py) | Workbook sheets and charts, PDF pages and native presentation objects |
| Browser | [app.js](static/app.js), [pages.js](static/pages.js), [decisions.js](static/decisions.js) | Navigation, shared state, interactive controls, charts, table handling and scenario editing |
| Presentation | [index.html](static/index.html), [style.css](static/style.css), [prism.js](static/prism.js) | Layout, visual hierarchy, responsive behavior and reusable controls |
| Verification and distribution | [tests](tests/), [catalogue.py](catalogue.py), [package_release.py](package_release.py) | Regression checks, physical file catalogue and archive assembly |

### Technology decisions

Python keeps numerical processing, statistics, optimization and document creation in one installation. Flask provides the local HTTP boundary. Pandas and NumPy handle tabular transformations and vectorized output. PyArrow supplies compressed Parquet storage. SQLite records mutable state without a separate database service.

Scikit-learn supplies model pipelines, regularization, tree ensembles and permutation importance. SciPy provides statistical distributions, tests and mixed-integer optimization through HiGHS. Statsmodels supplies regression inference, proportion intervals, standardized effects and power routines. This separation allows each method to use a maintained scientific implementation.

Native browser code and local ECharts support responsive views without a frontend build service. Lucide provides navigation icons. XlsxWriter, ReportLab and python-pptx build native reports. Openpyxl and pypdf help verify delivered documents. Playwright drives browser checks. Dependencies and their resolved versions appear in [requirements.in](requirements.in) and [requirements.txt](requirements.txt).

### Request and state flow

```mermaid
sequenceDiagram
    participant B as Browser
    participant A as Local Flask application
    participant S as SQLite
    participant D as Parquet and cached frames
    participant C as Calculation modules
    B->>A: Request active metadata and view
    A->>S: Resolve active path and saved scenarios
    A->>D: Get panel for baseline and window
    D-->>A: Evaluated campaign rows
    A->>C: Select periods and aggregate financial measures
    C-->>B: Filtered view, ledger and evidence
    B->>A: Submit decision configuration
    A->>C: Solve eligible allocation and comparisons
    C-->>B: Status, opportunities and sensitivity
    B->>A: Save named snapshot
    A->>S: Persist filters, configuration and result
```

### Local application interface

The home page is served by `GET /`. Static assets are located under `/static/`. A test-file download uses `GET /files/<path>` relative to the packaged test directory. Other operations use `POST /api/<operation>`. The table describes the internal browser contract and is useful for tracing errors.

| Operation | Inputs | Response or side effect |
|---|---|---|
| `meta` | Current filter context | Source identity, row counts, available dimensions, schema, scenarios, file paths, history and provider availability |
| `view` | Filters, dates, baseline type, window and weight | Current and earlier summaries, grouped measures, campaign rows, evidence and selected ledger |
| `timeline` | A focused campaign selection | Relative-day control, actual and expected paths for the first selected offer |
| `forecast` | Filters plus depth, days and horizon | Fit metadata, drivers, evaluation errors, bounds and projections or a sample warning |
| `elasticity` | Current scope | Slope, interval, sample size and price curve or a diagnostic |
| `incentive` | Offer design and budget | Response observations and highest-profit affordable offer |
| `experiment` | Campaign, test type, confidence, effect and comparison count | Arm outcomes, effect estimates, interval, significance and power information |
| `plan` | Current scope, objective, budget, rules and overrides | Decision result, comparisons, allocation, limits, gap or failure reason |
| `save` | Name, optional existing ID and snapshot | Inserts or replaces a dataset-linked scenario and returns the library |
| `delete` | Scenario ID | Deletes the matching snapshot for the active dataset |
| `preview` | Multipart files and optional JSON mapping | Validation summary, sample, detected types and staging token |
| `confirm` | Valid preview token and display name | Switches the active dataset and records its label |
| `generate` | Seed | Writes and activates a fresh simulated dataset |
| `restore` | No dataset payload | Returns the active pointer to the bundled demo |
| `analyst` | Question, context, plan, scenarios and consent | Mode label and locally constructed evidence statement |
| `export` | Format, filters, configuration, plan, selected scenarios and analytical context | Downloadable workbook, PDF or presentation |

The browser sends filter lists and dates separately from planning configuration. Non-finite numerical results are converted to JSON nulls. An empty selection returns an empty-state signal. Exceptions produce an error response with a diagnostic. This is a local implementation interface and has no external API versioning or authentication contract.

### Performance and persistence

The first analytical load reads the seven tables and joins daily sales to assignments. It reduces them by campaign, arm, product role and relative day before evaluating different windows. The full transaction table is excluded from the returned cached master dictionary after reduction. The initial join still requires working memory proportional to the input.

The process retains up to three dataset preparations, ten evaluated frame combinations and six forecasting fits. Evaluation keys include dataset path, follow-up window, baseline flag and attribution. Fit keys include dataset path and baseline choice, because the uplift target does not use post-event attribution. Global dimension filters operate on the evaluated campaign records.

A new upload or generated dataset receives a separate path. Direct replacement of files under an existing path should be followed by a process restart. Browser pagination reduces displayed rows but does not implement server-side pagination of the campaign response. The solver executes within an HTTP request. Asynchronous browser requests preserve the interface while the local process performs the calculation.

## 8. Analyst and reporting

### Evidence selection and privacy

The offline analyst constructs a finite set of statements from current results. It can highlight a high-profit mechanism, an unfavorable campaign with positive revenue growth, the cost of substitution, required uplift, a responsive retailer channel, forecast limitations, a solver summary or a selected scenario leader. If the relevant subset is absent, the statement can be unavailable.

The optional provider receives a request only when the caller opts in and a server-side credential is configured. The transmitted context can include the question, selected filters, calculated metrics, up to three campaign records, quality cautions, page context, the plan, scenario outputs and local evidence. The provider is asked to return a valid evidence key. The server checks that key before choosing the displayed statement. The application does not render an unrestricted provider-authored financial narrative.

A failed provider request falls back to the rule-based path. A missing or unrecognized key does not authorize the provider to invent a new calculation. The model is not an independent validator of source data. Uploaded records, local scenario snapshots and exported files can contain sensitive information even when no external provider is used.

### Excel workbook

The workbook is the detailed review artifact. It includes formatted numeric fields, frozen headings, filters, conditional treatment of financial losses, a summary chart and campaign profit-check formulas. Most values are exported calculation results. Changing workbook inputs does not rerun the Python models or the optimizer.

| Worksheet or group | Purpose |
|---|---|
| Executive Summary | Filtered portfolio totals and mechanism profit chart |
| Campaign Performance | Campaign-level analytical frame including source terms and derived fields |
| Financial Reconciliation | Gross, concession, net, product cost, contributions, expenses, external losses, profit and independent spreadsheet formula |
| Trade Spend | Linked ledger entries for selected campaign IDs |
| Promotional Uplift | Monthly grouped results by campaign start |
| Price Elasticity | Estimated relationship or diagnostic for the selection |
| Cannibalisation | Promoted and related products, quantities, loss and rate |
| Post-Promotion Impact | Actual and expected follow-up demand, forward units, lost contribution and gains |
| Channel Performance and Mechanisms | Comparable grouped financial summaries |
| Retailer Incentives | Historical campaign subset for this mechanism |
| Experiment Results | Default independent outlet test for selected campaigns with observations |
| Budget Allocation | Opportunity-level solver output when available |
| Strategy feasibility | Benchmarks, recommendation and feasibility checks |
| Scenario Comparison | Selected saved results |
| Assumptions | Source, filters, planning settings, solver status, scenario inputs, page context and ROI convention |
| Data Dictionary | Exported campaign field list with selected definitions. The full field contract is in Appendix A. |
| Forecast and Model comparison | Conditional sheets included with an active forecast projection |
| Price simulation | Conditional curve from the active price analysis |
| Incentive design | Conditional design inputs and recommended reward terms |

The Excel profit-check expression subtracts baseline contribution, separate costs and both estimated losses from actual contribution. It provides a second arithmetic path through the exported fields. It cannot independently prove the validity of the baseline or attribution model.

### Management documents

The six-page PDF and twelve-slide presentation use the same sequence of management topics. The PDF places two topics on each page. The PowerPoint uses native text and editable charts where series exist. Both draw their narrative from available analytical results.

| PDF page | Slides | Management question |
|---|---|---|
| 1 | 1–2 | What scope is covered and what return did the investment generate? |
| 2 | 3–4 | What decision is being made and which mechanisms led performance? |
| 3 | 5–6 | How did pricing and portfolio losses change commercial value? |
| 4 | 7–8 | How does channel composition matter and how is funding constrained? |
| 5 | 9–10 | Where should funding go and how do alternative strategies compare? |
| 6 | 11–12 | What is the projected impact and what should be validated before rollout? |

When a current plan is absent, the export path can solve a plan from submitted settings. Selected scenarios retain their own saved scope. If the solver has no usable recommendation, reports identify the limitation. For a detailed audit, retain the Excel assumptions sheet alongside the presentation or PDF. Long labels and serialized settings can be shortened in the management formats.

## 9. Quality assurance

### Test strategy and evidence

The implementation separates application regression tests from physical files intended for manual import. The documentation review reran the Python suite successfully. **85 tests passed. All 38 executable statements measured in finance.py were covered.** That coverage percentage applies only to the named module. The browser journey is a separate test program. Its previously recorded results, timings and environment are detailed in [TEST_REPORT.md](documentation/guides/TEST_REPORT.md).

| Area | Verification approach | Evidence location |
|---|---|---|
| Core financial logic | Independent reference arithmetic, return aggregation, zero denominators, impossible break-even and external losses | [Engine tests](tests/test_engine.py) |
| Statistical logic | Known independent-sample reference, effect size, interval, power, zero variance, paired and binary paths | [Engine tests](tests/test_engine.py) |
| Forecast and pricing | Chronological ordering, selected predictor exclusions, known errors, interval ordering, elasticity diagnostics | [Engine tests](tests/test_engine.py) |
| Optimization | Known continuous solution, exhaustive binary comparison, diminishing returns, entry costs, floors, caps, status and all objectives | [Engine tests](tests/test_engine.py) |
| Dataset integrity | Scale checks, seeded repeatability, duplication checks and ledger reconciliation | [Engine tests](tests/test_engine.py) |
| File handling | Valid and invalid files, linked CSV collection, bulk pair, formula rejection, workbook-driven reference checks | [I/O tests](tests/test_io.py) |
| Integration | Scoped API responses, saved plan persistence and reopened export contents | [I/O tests](tests/test_io.py) |
| Browser | Navigation, filtering, investigation, analyst, objective changes, saved plans, downloads, uploads and restoration | [Browser journey](tests/browser.py) |
| Visual review | Desktop page capture, mobile overview and documented width checks | [Inspection tool](inspect_ui.py) and [screen captures](screenshots/) |
| Release | ZIP integrity and independent extracted-source checks | [Packaging tool](package_release.py) and [release instructions](README.md#package-a-release) |

### Physical fixture collection

The collection includes populated templates, three standalone valid workbook sizes, linked CSVs, seventeen standalone commercial cases, twelve intentionally invalid files, eleven edge cases, reference outputs, a full bulk dataset and sample management exports. The [test collection manual](test_files/README.md) explains the expected import behavior. The [file index](test_files/TEST_FILE_INDEX.xlsx) records file names, purposes and checks.

| Group | What it establishes | Review boundary |
|---|---|---|
| Templates and valid inputs | Expected names, relationships and normal processing | Passing the schema does not verify business provenance |
| Commercial cases | Focused investigation of each analytical decision | Small panels may intentionally lack training volume |
| Invalid datasets | Rejection of structural, financial and relationship defects | Additional real-world defects remain possible |
| Edge cases | Controlled behavior on absent activity, zero values, weak variation, limited scope and conflicting funding | Unavailable metrics can be an appropriate outcome |
| Independent references | Separately specified mathematical expectations for regressions | Does not demonstrate that assumed consumer behavior holds |
| Bulk pair | End-to-end parsing and evaluation of the compressed transaction history | Single-machine verification does not establish concurrent-user capacity |
| Sample exports | Reopenable review artifacts | Desktop Office rendering remains a separate visual check |

### Reproducibility checklist

- Preserve the source version, pinned requirements and simulation seed or uploaded dataset identifier.
- Record current and comparison dates, all commercial filters, baseline choice, attribution and requested window.
- Record available follow-up days, exclusions and relevant data-quality warnings.
- Retain the forecast training and test periods, benchmark, target definition and error measures.
- Save the objective, budget, active limits, manual shares, overrides, solver status and reported gap.
- Review whether selected scenarios use the same candidate population and time basis.
- Save the workbook and management report together. Check the scope and distinguish conditional estimates from observations.
- Re-run the regression and browser tests after changing the commercial logic, schema, browser interactions or export writers.

## 10. Operational boundaries

### Known limitations and appropriate safeguards

| Limitation | Consequence | Recommended review |
|---|---|---|
| Fictional observations and assumed territorial characteristics | No empirical claim about actual Bangladesh consumer behavior follows from the simulation | Replace assumptions with authorized observations and review local market definitions |
| One assignment per outlet and one declared substitute | Complex overlapping promotional histories cannot be decomposed automatically | Prepare separate nonduplicated exposures or design a richer measurement model |
| Proportional control trend | Nonparallel demand movements can distort incremental estimates | Compare pre-trends, benchmark sensitivity and missing-day coverage |
| Shared loss attribution fraction | Displacement and forward buying can have different causal mechanisms | Examine independent sensitivity cases and collect direct substitution evidence |
| Finite follow-up | Late campaigns can appear less affected by future demand loss | Compare panels with common observed windows |
| Historical price variation | Discount selection can be confounded with campaign and channel | Use controlled price tests before claiming a causal elasticity |
| Repeat-portfolio forecast | Common discount and duration may describe an unrealistic mixture of offers | Limit scope to commercially compatible offers |
| Assumed incentive participation | Payment basis may change behavior beyond the payout arithmetic | Pilot both structures and observe actual qualification behavior |
| Estimated household conversion | Unique reach and adoption are modeled proxies | Validate against appropriately de-duplicated buyer observations |
| Planning curves and capped opportunity set | Optimization may prefer offers whose historical gains were noisy | Hold out future pilots and compare projected and realized contribution |
| Local persistence and shared tabs | No multi-user isolation, granular access rights or immutable audit log | Use a controlled single-operator environment and protect backups |
| Optional external service | Sensitive information can leave the machine when consent is enabled | Review the payload, provider and authority to share the selected data |
| Platform and document verification | Windows, Linux and live external AI behavior were not independently tested in the recorded run | Test intended deployment environments and target Office viewers before distribution |

### Commercial sign-off

The main question for management is whether the action remains attractive when plausible assumptions change. Finance should reconcile price concessions and separate spend. Trade marketing should confirm that proposed offers can be executed. The research lead should review treatment assignment, control quality and the minimum effect worth detecting. The budget owner should approve the objective, limits and acceptable downside explicitly.

A defensible rollout starts with a defined pilot population, predeclared primary outcome, appropriate control group, cost ledger and follow-up window. The team can then compare realized results with the saved forecast and allocation, document material deviations and update assumptions before expanding. PromoPilot supports that review. It does not execute or authorize the rollout.

## Appendix A. Field definitions

Use the exact worksheet names below and the header row in the templates. Keys are unique and non-null. ISO dates have no time component. Numeric IDs use integers by default. String IDs are case-sensitive. Measures use BDT, physical units, days or decimal fractions as indicated. Counts and prices are nonnegative, with positive standard prices. Blank exposure and related fields mean none. Empty campaign assignments are reserved for non-promotional panels. Other standard fields are required. Use values only. Optional currency must be BDT.

### products

|Field|Meaning and type|
|---|---|
|sku|Text primary key|
|brandId, brand|Integer brand identifier and display name|
|category|Personal care, Hair care, Home care, Food & beverages, Oral care or Hygiene|
|product, variant, pack|Name, variant and pack description, text|
|price, cost|Standard price and variable manufacturing cost in BDT per unit. Standard contribution is price minus cost|
|launch, status|Launch date and lifecycle label|

### geography

districtId is the integer key. district is the English district name. divisionId and division identify its parent. urban is a simulated urban share in [0,1]. See ARCHITECTURE for the source and corrections.

### outlets

outlet is the assignment key. districtId links geography. channel is General Trade, Modern Trade, Wholesale, E-commerce or Convenience Stores. size is a positive relative sales intensity. area is Urban or Rural. campaign links promotions. arm is Treatment or Control. Each outlet belongs to a single panel. The assignment defines eligible outlets, channel and district for its campaign.

### promotions

|Field|Meaning and type|
|---|---|
|campaign, name|Text key and campaign label|
|sku, related|Product foreign keys for promoted and substitute SKUs|
|method|Retailer incentives, Consumer discounts, Visibility campaigns, Product bundling or Sampling campaigns|
|start, end|Inclusive dates, end on or after start|
|planned|Approved BDT budget|
|discount, rate|Consumer concession and retailer incentive fractions in [0,1]|
|fixed, variable|Separate BDT cost per campaign and per actual promoted unit|
|objective, state|Commercial goal and status text|
|stock, available|Eligible slow stock and incremental supply ceiling, whole units|
|population|Assumed eligible households, whole count|
|new|Launch-program eligibility, 0 or 1|
|budget, minimumSpend|Optional edge-case planning defaults, BDT|

Actual expenditure is the sum of linked ledger entries. Relationships to products, outlets, cohorts and assignment arms live on the campaign and outlet records. The eligible population has no person-level identifiers. Multiple campaigns may run concurrently in distinct panels.

### sales

transaction is the primary key. date, outlet and sku are a unique daily observation, with foreign keys to outlets and products. units is a whole count including zero. price and realized are list and realized unit BDT, with realized no greater than price. cost is variable BDT per unit. gross and net equal units times the respective prices. exposure contains the campaign key only on treatment sales of the promoted product inside the offer period. Other rows provide pre, control, post or related-product observations. Zero demand requires an explicit zero row.

### trade_spend

entry is the text key. campaign is the foreign key, date is posting date. kind is Fixed, Variable or Price. amount is nonnegative posted BDT. Fixed and Variable are separate expenses. Price is included in net sales. Entries are assigned wholly to their campaign. Cross-checks allow half a paisa plus floating-point tolerance.

### experiments

campaign and outlet form the composite key, joined to the assignment arm. pre and post are daily mean units before and during the campaign. trial is an observed binary trial indicator. The campaign is the experiment identifier. Sample size is the count of assignment units per arm. Paired measurements compare the same outlet over time.

### Local state and derived records

SQLite history(path, name) keys each activated dataset by its local path. active(path) stores one current path. scenarios(id, path, name, body) uses a UUID key, dataset link, display text and JSON containing filters, config and plan. Filters store start-date ranges, dimension arrays, benchmark flag, attribution fraction and post window. Config contains the objective, BDT budget, optional bounds, manual percentages and response multipliers. Plan contains solver status, active and binding limits, gap, allocation rows, strategy totals and sensitivity points. See METHODOLOGY for derived financial fields. Undefined ratios are null and displayed as a dash.

## Appendix B. Technical references

- [README and complete user manual](README.md) — startup, operational procedures, troubleshooting and linked file inventories.
- [Architecture](documentation/guides/ARCHITECTURE.md) — data flow, persistence and geography provenance.
- [Methodology](documentation/guides/METHODOLOGY.md) — standalone analytical reference.
- [Data dictionary](documentation/guides/DATA_DICTIONARY.md) — canonical input and storage definitions.
- [Short user guide](documentation/guides/USER_GUIDE.md) — abbreviated operating instructions.
- [Test report](documentation/guides/TEST_REPORT.md) — recorded test evidence, timing observations and verification limits.
- [Source dependency pins](requirements.txt) and [environment template](.env.example) — local runtime setup.
- [Documentation directory](documentation/) — boundary processing, fixture manifest and third-party notices.

The source and documentation are intended for local analytical review. Feature descriptions refer to the current implementation. No affiliation with a real manufacturer or retailer is implied.
