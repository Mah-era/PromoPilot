# PromoPilot

**Trade Promotion Effectiveness & Budget Optimization Engine**

**[Open PromoPilot in your browser](https://mah-era.github.io/PromoPilot/)** · [Download the local application](https://github.com/Mah-era/PromoPilot/releases/latest)

The live edition runs the analytical engine on your device. Allow roughly 75 MiB for the initial download and keep the tab open while the campaign panel loads. A desktop browser is recommended for large datasets. No installation or shared server database is needed.

### Using the live edition

- Choose a page from the left rail. You can filter campaigns, run forecasts, optimize allocations, save scenarios, validate uploads and generate reports directly in the browser.
- The browser stores the workspace in IndexedDB and display preferences in local storage. Use one tab for edits. Each browser profile has its own data. Clearing site data, closing a private session or losing browser storage can erase your work. Keep original import files and download important results.
- The web edition uses the built-in rule-based analyst. Optional external AI routing requires the local installation below. No private API key is bundled in the public site.
- The public site runs on a shared GitHub Pages origin. Use the local installation for sensitive company files.

### How the hosted version works

The [gh-pages branch](https://github.com/Mah-era/PromoPilot/tree/gh-pages) contains the published application. Its [worker](https://github.com/Mah-era/PromoPilot/blob/gh-pages/worker.js) loads Pyodide 0.29.3, scientific packages, Python modules and the bundled data. It dispatches requests in memory through Flask's test client. The browser computes results and downloads report bytes without a Python server. The Python engine in the deployment archive uses the browser's persistent storage directory for generated datasets. The main branch remains the standalone local application. Changes to main require a separate deployment to gh-pages.

PromoPilot helps a commercial team answer two questions. Which promotions earned their cost after allowing for substitution and buying ahead? Where should the next **৳10,000,000** go if the goal is profit, volume, reach, adoption or clearance?

This is an independent analytical prototype using simulated FMCG data. **Aurevia Consumer Products** and its brands are fictional. The market is Bangladesh, the reporting currency is BDT (৳), and campaign dates are local business dates in Asia/Dhaka. The application runs locally without an account. The included demonstration works without an AI subscription.

[Read the detailed project report](PROJECT_REPORT.md) · [See the five-minute interview guide](documentation/guides/INTERVIEW_GUIDE.md) · [Open the test file index](test_files/TEST_FILE_INDEX.xlsx)

![Executive Overview with investment, uplift, returns and sales trends](screenshots/00.png)

## Contents

1. [Choose a starting point](#choose-a-starting-point)
2. [Install and launch](#install-and-launch)
3. [First session](#first-session)
4. [Controls shared across pages](#controls-shared-across-pages)
5. [User manual for all eleven pages](#user-manual-for-all-eleven-pages)
6. [Import a workbook or CSV collection](#import-a-workbook-or-csv-collection)
7. [Ask PromoPilot Analyst](#ask-promopilot-analyst)
8. [Create and check reports](#create-and-check-reports)
9. [Save, restore and protect your work](#save-restore-and-protect-your-work)
10. [Project directories and file reference](#project-directories-and-file-reference)
11. [Rebuild and verify the project](#rebuild-and-verify-the-project)
12. [Troubleshooting](#troubleshooting)
13. [Documentation and credits](#documentation-and-credits)

## Choose a starting point

| Your task | Start here | What you should leave with |
|---|---|---|
| Show the project in an interview | [First session](#first-session) | Two competing funding plans and a management deck |
| Explain a campaign loss | [Promotion Performance](#02-promotion-performance) | A contribution bridge, required volume and ledger tie-out |
| Assess a repeat offer | [Demand & Uplift](#03-demand--uplift) | A forecast with error measures and ranges |
| Check a proposed discount | [Pricing & Cannibalisation](#04-pricing--cannibalisation) | A price simulation and related-product loss estimate |
| Review budget controls | [Trade Spend](#05-trade-spend) | Overspends by campaign and their component entries |
| Choose a retail channel | [Channel Intelligence](#06-channel-intelligence) | A comparison with brand and mechanism mix visible |
| Design a retailer payout | [Retailer Incentives](#07-retailer-incentives) | An affordable rate under a stated reward structure |
| Plan an outlet trial | [Experiment Analysis](#08-experiment-analysis) | A target effect, power and sample size per arm |
| Decide how to allocate investment | [Budget Optimizer](#09-budget-optimizer) | A feasible allocation with benchmarks and limits |
| Test alternative assumptions | [Scenario Lab](#10-scenario-lab) | Up to four comparable saved snapshots |
| Evaluate your own input | [Data Workspace](#11-data-workspace) | A validated local panel or a diagnostic report |
| Understand or change the implementation | [File reference](#project-directories-and-file-reference) | Entry points, dependencies, calculation modules and tests |

## Install and launch

### What you need

- A writable copy of the extracted **PromoPilot** directory. It should contain `app.py`, `requirements.txt`, `static/` and `data/demo/` together. Do not run scripts from inside a ZIP viewer.
- A 64-bit Python 3.14 installation with pip and venv. The recorded macOS verification used Python 3.14.8 on Apple Silicon. The supplied Windows and Linux paths have not been run on those systems.
- A modern browser. Chromium was used for the recorded browser tests. A wide window is convenient for comparison tables.
- Internet access for the initial package installation. The demo, browser assets and analytical engine live locally. Installing Playwright's Chromium browser is only necessary to run the automated browser checks.
- Write access for the virtual environment, local database, validated previews and new datasets. Allow additional memory for bulk imports, which are read into memory before reduction.

**Which archive?** `PromoPilot_Source.zip` contains the application, demo, documentation, screenshots and test collection. `PromoPilot_Test_Files.zip` is the separately distributable collection for someone who already has the application. There is no need to extract the test ZIP over a source installation.

### macOS or Linux

Open Terminal in the extracted directory. If you are in its parent folder, enter `cd PromoPilot` first.

```sh
python3 --version
sh start.sh
```

The script changes to its own directory, creates `.venv` if absent, installs the pinned packages and runs `launch.py`. It uses the Python resolved by `python3`. If this points to a different version, create the environment explicitly with `python3.14 -m venv .venv` before the first launch.

### Windows

With the Python launcher installed, double-click `start.bat`. To see messages if the window closes, open Command Prompt in the extracted directory and run the following.

```bat
py -3.14 --version
start.bat
```

From PowerShell use `.\start.bat`. The batch file uses the environment's Python executable directly. It requires no PowerShell activation script.

### Manual setup for development

Use one of these sequences in the folder containing `app.py`. Calling the environment's executable explicitly helps avoid installing packages into an unrelated Python installation.

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

**Windows PowerShell**

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5080](http://127.0.0.1:5080). The startup scripts request a browser window automatically. Running `app.py` directly starts only the server. Keep the terminal open. Stop the server with **Ctrl+C**. Closing the browser tab alone leaves the process running.

### Configuration reference

The optional `.env` file belongs next to `app.py`. Change settings before starting the process. Restart after editing. Do not put secrets in browser code or share a populated environment file.

| Setting | Default | Purpose |
|---|---|---|
| `PORT` | `5080` | Local HTTP port. If changed to 5081, open `http://127.0.0.1:5081`. |
| `NO_BROWSER` | Unset | Any nonempty value suppresses automatic browser opening by `launch.py`. |
| `DB` | `data/state.db` | SQLite file for the active pointer, activation history and scenarios. Its parent must exist. |
| `UPLOAD_DIR` | `data` | Storage root for successful upload previews and confirmed uploads. Keep the path stable while the corresponding SQLite records exist. |
| `AI_URL` | Unset | Full compatible chat completions endpoint used only for optional remote evidence selection. |
| `AI_MODEL` | Unset | Model identifier understood by that endpoint. |
| `AI_KEY` | Unset | Server-side bearer credential. Its presence enables the remote opt-in control. |

For a different port on macOS or Linux, run `PORT=5081 sh start.sh`. In PowerShell, set `$env:PORT = "5081"` on one line and run `.\start.bat` on the next. Keep the service on loopback. It is a local development server with shared state and no authentication.

## First session

### Check that the demonstration is ready

1. Open **Data Workspace**. If another dataset is active, choose **Restore demonstration data** and confirm the switch. This activates the files currently stored under `data/demo/`.
2. Confirm **1,290,600** sales rows, **14,400** outlets, **720** promotions, **150** products, **15** brands and **64** districts. Use International display to avoid compact abbreviations.
3. Return to **Executive Overview**. Open **Filters** and choose **Reset all**. The supplied seed uses January–December 2026 against January–December 2025, with 240 starting campaigns each year.
4. Confirm **Matched trend**, **14** post days and **50%** loss attribution. Read the source label before quoting any number. Imported datasets use different initial assumptions.

### Complete a commercial review

1. Read the overview figures and identify a mechanism worth investigating.
2. Search Promotion Performance for an offer with growing revenue and declining profit.
3. Open the campaign drawer and review its contribution bridge and break-even requirement.
4. Focus the campaign, inspect its daily demand and review its related product.
5. Reset the campaign filter, then define the products and markets eligible for funding.
6. Optimize for profit, save the plan and repeat with the volume objective while keeping the other inputs fixed.
7. Compare the saved snapshots in Scenario Lab. Review feasibility and sensitivity before exporting management reports.

The annual historical spend and the proposed funding envelope represent different decisions. Use the optimizer's Historical comparator for a same-budget comparison.

## Controls shared across pages

### Navigation and display

Select the panel icon at the top of the left rail to reveal the page names. The expanded menu groups pages under Workspace, Analytics, Planning and Data. Select a page to close the menu, or press **Escape**. The PromoPilot mark returns to Executive Overview. On smaller screens, use the menu button at the top left. The small iridescent orb opens **Ask Analyst** and the download arrow opens **Export report**. Scroll wide tables horizontally inside their own containers.

The light in the page heading responds to pointer movement and taps. Use the system setting for reduced motion to keep the material still. If WebGL 2 is unavailable, the application uses a local still of the same design. All controls remain available.

| Display mode | Ten million taka | When to use it |
|---|---|---|
| Compact | ৳10.00M | Portfolio summaries and screenshots |
| International | ৳10,000,000 | Reconciliation and precise comparisons |
| South Asian | ৳1 crore | Local presentations. ৳2,500,000 appears as ৳25 lakh. |

The display menu affects presentation. Enter monetary inputs in whole BDT or decimals, without currency symbols, grouping separators, “M” or “crore”. A rate input labelled **%** accepts `8` for 8%. In imported tables, a fractional rate of 8% is `0.08`. Changes in rates use percentage points. Changes in monetary totals use relative percentages.

### Dates, scope and assumptions

1. Open the date button or **Filters**. Set **From** and **To** for the current period, then **Compare from** and **Compare to** for the earlier period. Both endpoints are inclusive.
2. Choose **Matched trend** for contemporaneous control adjustment or **Pre-period mean** for the simpler benchmark. Enter a post window of 1–28 days. Common choices are 7, 14, 21 and 28.
3. Set **Loss attribution (%)** between 0 and 100. The same proportion applies to related-product declines and follow-up shortfalls. Choose **Apply dates & assumptions** before moving to a different selector.
4. Use the quick selectors for division, brand, channel and mechanism. The Filters drawer also exposes district, category, SKU, campaign and campaign state.
5. Search inside a selector. Check one or several entries. **Select all** checks visible matches, **Clear** removes the checks, and **Apply filters** commits the selection. An empty selection means all values for that dimension.
6. Recheck the active summary. Division limits district choices. Category and brand narrow the product choices. Changing a parent can clear child or campaign selections. Conditions in different dimensions combine, while multiple choices in one dimension are alternatives.

**Date example.** A ten-day campaign beginning June 28 belongs to June even when it ends in July. Selecting July alone excludes it. Filtering a campaign does not cut its sales panel at the report boundary. Follow-up observations remain available to the selected window if recorded.

**Comparison warning.** The comparison period uses the same selected dimensions. A unique campaign ID often has no earlier match. A missing comparison or an undefined denominator is shown as unavailable. A blank comparison range can include all available history. Always check the comparison dates before interpreting a change.

### Tables, charts and saved state

| Interaction | Scope and effect |
|---|---|
| Search rows | Filters that table's records only. It does not change the KPIs or the main report scope. |
| Column heading | Sorts the table. Select the same heading again to reverse order. |
| Columns | Shows or hides fields in tables that have a column menu. |
| Previous / Next | Moves through the locally filtered rows. |
| CSV | Downloads the visible fields across the filtered table, including other pages of rows. |
| Campaign row or investment scatter point | Opens details for that campaign. Use Escape or the close control to return. |
| Spend segment, mapped district or grouped drill-down row | Can change global scope. Check the filter summary after clicking. |
| Hover | Reveals plotted values or the definition behind a KPI with an information icon. |
| Format or page change | Can redraw local controls. Save a plan or export a calculation before leaving the page. |

Filters and numbering preference live in browser storage. Dataset selection and scenarios live on the server in SQLite. Table searches and unsaved local inputs do not constitute saved scenarios.

## User manual for all eleven pages

### 01 Executive Overview

**Decision:** Should management investigate a particular mechanism, market or offer before committing more money?

Read incremental profit, promotion ROI, trade spend and incremental revenue across the top. Sales uplift sits under the sales trend. Budget utilization sits under the mechanism breakdown. Read the numerator and denominator before comparing percentages. For example, investment can rise while utilization falls if the approved plan grows faster.

| Measure | What it measures | What to check next |
|---|---|---|
| Total trade spend | Price concessions plus separate campaign expenditure | Did the increase come from discount depth, payout rate or more campaigns? |
| Incremental revenue | Realized sales less sales expected without the promotion | Was the extra revenue enough to recover margin? |
| Incremental profit | Extra contribution after separate costs, substitution and follow-up losses | Which loss component changes the decision? |
| Trade promotion ROI | Total incremental profit divided by total economic investment | Is the return positive at material scale? |
| Sales uplift | Extra promoted units divided by expected promoted units | Does the volume gain survive displacement and the post-period dip? |
| Budget utilization | Investment divided by planned campaign spend | Is a variance intentional and affordable? |

Switch the sales trend between **Units** and **Revenue**. Points represent the total for campaigns starting in each month. A high month may contain more or larger campaigns. Compare the spend bars with the mechanism table. Select a mechanism bar or a district on the map to narrow the analysis. Grey regions lack matching data. Read the profit bridge from incremental contribution through separate costs and estimated losses. Use the investment-versus-ROI chart and the top and bottom campaign rows to investigate outliers.

### 02 Promotion Performance

![Searchable campaign results and linked financial analysis](screenshots/01.png)

**Decision:** Which campaigns deserve a repeat, redesign or pause?

The ranking above the table orders campaigns by incremental profit. Hover over a bar for the amount, or select it to inspect the campaign.

1. Apply the mechanism filter or **Status**. The bundled historical campaigns are completed. New statuses come from the imported campaign records.
2. Sort the profit heading to find large losses. Use the revenue and profitability matrix to distinguish offers that grew revenue while destroying profit from those that missed both targets.
3. Search by campaign ID, product brand, geography or text in a displayed field. Click a row, or a point on **Spend vs ROI**. Offers without a defined ROI cannot appear as valid ROI points.
4. In the drawer, check dates, channel, pack and mechanism. Compare actual and required uplift. Follow gross revenue through concessions, net sales, product costs, baseline contribution, separate expenses, substitution, post loss and profit.
5. Read **Break-even analysis**. Required volume is total promotional sales needed to cover the baseline contribution and losses. Required extra units exclude the baseline. A negative safety margin means observed units fell short.
6. Compare pre, event and follow-up observations. Their durations differ. Check the ledger at the bottom. A Price entry is already in net sales.
7. Select **Focus campaign** to make the ID a global filter and move to demand analysis. Select **Ask Analyst** inside the drawer for campaign-specific evidence.

### 03 Demand & Uplift

![Historical and counterfactual demand controls](screenshots/02.png)

**Decision:** How many units were genuinely additional, and how uncertain is a repeat?

- **Promotional demand** aggregates campaign starts by month. Compare the actual and baseline series with incremental units. Use **Baseline & window** to change the counterfactual, post days or attribution.
- **Daily demand around the offer** uses a local campaign selector. Day 0 is the start. Shading identifies live days. The reference line tracks the chosen baseline for the promoted product. Selecting one daily plot does not by itself restrict the portfolio forecast.
- **Campaign counterfactuals** provides the benchmark, selected baseline, approximate uncertainty half-width, actuals, observed follow-up days and profitability for individual campaigns.
- **Forecast a repeat campaign** applies the configured terms to the entire filtered mix. Filter first if the intended exercise concerns just one product, mechanism or channel.

| Forecast input | Initial value | Allowed range | Practical meaning |
|---|---:|---:|---|
| Discount | 8% | 0–60% | Common proposed price reduction across selected offers |
| Duration | 10 days | 1–90 whole days | Length of each repeated offer |
| Horizon | 6 months | 1–24 whole months | Number of future monthly repetitions after the dataset's latest campaign month |

Press **Forecast** after editing. Compare baseline, expected units, bounds, uplift, net revenue and profit. Read the training and test dates separately from the global date filter. The model trains on the broader dataset for the chosen baseline. A restricted scope determines the repeat mix.

**Exercise.** Keep duration and horizon fixed, forecast an 8% discount, export the workbook, then try 12%. Compare profit alongside units. Use the same selection and attribution in both runs. The forecast controls and the Budget Optimizer's discount override have different scopes.

### 04 Pricing & Cannibalisation

![Price elasticity estimate and price adjustment controls](screenshots/03.png)

**Decision:** Would a proposed price change improve own-product contribution, and what might happen elsewhere in the portfolio?

**Price elasticity**

1. Start with enough campaigns to support estimation. The engine needs at least 15 usable offers, three distinct relative prices and independent price variation after controls.
2. Inspect the coefficient, robust 95% interval, sample size and classification. Around −1, quantity responds approximately proportionally to price. More negative values indicate greater sensitivity. An unexpected positive estimate warrants investigation.
3. Move the price adjustment slider from −25% to +25%. Compare baseline and simulated units, revenue, contribution, profit change and midpoint elasticity. At zero change the midpoint price denominator is zero, so arc elasticity is unavailable.
4. Compare the three curves. The price that maximizes revenue need not maximize contribution. The simulator holds unit cost fixed and excludes other campaign effects.

**Cannibalisation**

Switch tabs to compare the promoted SKU, related SKU, expected related units, observed units, displaced quantity, displacement rate, contribution loss and immediate versus net uplift. The heatmap uses promoted SKUs across columns. Verify the pair in the product master before interpreting the gap as substitution.

Try **0%, 50% and 100% attribution** on one campaign. At 0%, the model gives no loss credit to the promotion. At 100%, the eligible positive shortfall is fully attributed, subject to the displacement cap. If the sign of profit changes, report the result as sensitive to attribution.

### 05 Trade Spend

![Planned and actual investment with grouped spend tables](screenshots/04.png)

**Decision:** Where did actual investment diverge from approval?

1. Compare planned, actual, remaining, variance and utilization. A **positive variance** means an overspend. A negative remaining balance expresses the same problem.
2. Examine the monthly chart. Amounts follow campaign start month, which may differ from the ledger posting month.
3. Select a brand, mechanism, channel or district in its grouped table. Confirm the global summary changed.
4. Open a campaign in **Campaign budgets**. Compare the drawer's investment with ledger lines filtered to that ID.
5. Use the ledger's **CSV** button for line-level review. Export the complete workbook when the reviewer needs campaign context and the reconciliation formula.

| Ledger category | What the amount represents | Profit treatment |
|---|---|---|
| Fixed | Setup, placement or other fixed campaign cost | Deduct once as a separate expense |
| Variable | Posted sales-dependent payout | Deduct once as a separate expense |
| Price | Difference between gross and realized sales | Include in investment. Net sales already reflect this reduction. |

**Reconciliation exercise.** Load [case 08](test_files/03_business_cases/08_budget_overrun.xlsx). Find the positive variance and reconcile total investment against the three ledger categories. Restore the demo before comparing 2026 channels.

### 06 Channel Intelligence

![Channel scorecard, returns and incremental profit](screenshots/05.png)

**Decision:** Does a channel's higher total profit reflect better economics or simply more funded campaigns?

Switch **Channel returns** between **Promotion ROI** and **Incremental profit**. Select a row in **Profit by channel** to focus on that channel. Use **Compare channels** to select two or more of General Trade, Modern Trade, Wholesale, E-commerce and Convenience Stores. Start with a common brand or mechanism. Broaden the product selection if one of the channels has no observations.

1. Compare spend and campaign count alongside incremental units and revenue.
2. Check profit, portfolio ROI and uplift. ROI is investment-weighted through the ratio of totals. Uplift is based on aggregate baseline units.
3. Review substitution, post loss, break-even rate and profit per campaign. A small number of exceptionally large campaigns can dominate totals.
4. Read the mechanism-by-channel and brand-by-channel grids. The mechanism leader is ranked by total profit within the selected channel. A leader can still have a negative result.
5. Click a scorecard row to focus on one channel. Reopen **Compare channels** to restore the multi-channel comparison.

### 07 Retailer Incentives

![Retailer incentive design and response curves](screenshots/06.png)

**Decision:** What is the most profitable affordable rate for a specified retailer reward design?

| Input | Initial value | Interpretation |
|---|---:|---|
| Rate (%) | 4 | Candidate reward rate, 0–20 in 0.25 percentage-point steps |
| Fixed per qualifier | ৳100 | Fixed payment to each expected qualifying participant |
| Threshold (units) | 1,200 | Qualification target per participant over the offer |
| Eligible retailers | 200 | Potential retailer pool, from 1 to 1,000,000 |
| Duration (days) | 14 | Sales window from 1 to 365 days |
| Available BDT | ৳1,000,000 | Ceiling for expected retailer payouts |
| Payout basis | All qualifying units | Switch to Incremental only to remove baseline units from the percentage base |

Press **Calculate**. The cards describe the recommended offer. Read the table to compare it with the current offer. Use the participation and profit curves to see whether higher payments still create enough volume. The number of participants can be fractional because it is an expectation.

If the current design exceeds the budget, it can still appear for comparison. If even low rates are unaffordable, reduce the fixed award or eligible pool and calculate again. The incentive budget is separate from the portfolio optimizer's BDT 10 million envelope. There is no automatic transfer of this calculator's results.

### 08 Experiment Analysis

![Outlet comparison, effect interval, power and sample size](screenshots/07.png)

**Decision:** Is there enough evidence to repeat the offer or collect more data?

| Test | Choose it when | What the comparison means |
|---|---|---|
| Welch | Distinct treated and control outlets have continuous outcomes | Mean daily event units at treated outlets minus those at controls |
| Paired | The same treated outlets have pre and event measurements | Within-outlet change. Shared seasonal shifts can remain. |
| Trial | Each outlet has a binary trial indicator | Difference in observed trial proportions between arms |

1. Select the campaign and test. Confirm the outcome and assignment unit in the input. Each outlet contributes one measurement per applicable period.
2. Choose 90%, 95% or 99% confidence. The default is 95%. Enter how many related hypotheses belong to the family. The application divides the error allowance by that count.
3. Set a target standardized effect between 0.01 and 5. The initial value is 0.5. This is a standardized effect size, not a 50% uplift.
4. Choose **Calculate power**. Read the means, absolute difference, relative change, p-value, effect size, interval and sorted outcomes together.
5. Check power, minimum detectable effect and required sample size. Planning targets 80% power. For independent groups, required N is per arm. For paired analysis, it is the number of complete pairs.
6. Open the same campaign's financial bridge. A significant uplift can be unprofitable. An inconclusive result cannot demonstrate equal performance.

Use [case 10](test_files/03_business_cases/10_ab_testing_significant.xlsx) and [case 11](test_files/03_business_cases/11_ab_testing_insignificant.xlsx) to compare clear and inconclusive Welch results. For very small binary cells, treat normal-approximation results cautiously.

### 09 Budget Optimizer

![Funding configuration, solver status and recommended allocation](screenshots/08.png)

**Decision:** How should a finite budget be distributed across eligible offers for one explicit objective?

#### Define the opportunity set

Reset unintended global filters. Select the products, markets, channels and mechanisms that could plausibly run. The solver uses up to the 300 most recent eligible placements with positive observed investment and baseline demand. The default year contains 240 campaigns. Selecting three years does not triple the candidate limit.

Select the large amount to type a nonnegative BDT budget, or drag the slider to adjust it. The field shows grouping separators after you leave it. You can type an amount above the current slider maximum to extend its range. Select **one** objective. The [historical allocation](screenshots/plan.png) shows the selected campaigns before you solve.

| Objective | Quantity the solver maximizes | Additional check before approval |
|---|---|---|
| Maximize incremental profit | Net incremental BDT | Check loss assumptions and sensitivity to lower response |
| Maximize sales volume | Net incremental units after estimated displacement and forward buying | Add an ROI floor if volume cannot subsidize losses |
| Increase market penetration | Modeled additional buying households | Validate audience overlap and conversion assumptions |
| Accelerate new product adoption | Modeled first purchases of eligible launch products | Check the `new` flag and cost of acquisition |
| Clear slow-moving inventory | Incremental clearance bounded by eligible stock | Validate stock quantities and contribution risk |

#### Configure constraints

Open **Allocation limits · BDT**, choose **Add limit**, select the dimension and value, then enter a minimum, maximum or both. You can constrain a mechanism, brand, channel, division, district, SKU, category or campaign. Use **Remove** to delete a rule.

| Commercial control | How to use it | Frequent interpretation error |
|---|---|---|
| Maximum discount (%) | Enter `10` to exclude effective depths above 10% | This is an eligibility ceiling. It does not automatically cut every deeper discount to 10%. |
| ROI floor (%) | Enter `20` for a portfolio target of at least 20% | Individual campaigns may return less than this. |
| Margin floor (%) | Limits aggregate incremental contribution relative to incremental revenue | Inspect the denominator if revenue is near zero or negative. |
| Retailer cap | Limits treatment outlets across active opportunities | This counts assigned outlets, not expected participation from the incentive calculator. |
| Minimum BDT | Minimum viable spend for each funded opportunity | This does not force every opportunity to activate. |
| Activation cost (% of model) | 100 preserves the modeled setup cost, 120 raises it by one fifth | This scales a cost. It is not a percentage of the total budget. |
| Require full spend | Forces allocated spend to equal the available budget | Can force poor offers or make the problem infeasible. |
| Respect available units | Enabled by default. Applies an incremental supply ceiling. | The separate slow-stock cap still defines the clearance objective. |
| Exclude campaign IDs | Enter comma-separated IDs in the active selection | An unknown ID must be corrected before solving. |
| Exclusive group | Enter IDs that cannot be funded together | At most one member may activate. The audience rule also applies. |

Leaving an optional numeric limit blank disables that extra rule. Entering zero is a real bound. The model always treats offers in the same district and channel as competing for the same audience.

#### Set scenario assumptions and manual shares

- **Discount** changes consumer-discount opportunities. **Incentive** changes retailer-incentive offers. **Duration** sets a common campaign length. Blank absolute fields preserve the original values.
- **Response**, **Substitution**, **Post loss** and **Unit cost** are multipliers expressed as percentages. Enter `80` to use 80% of the reference value. Enter `120` to raise it by 20%. These controls can be combined.
- **Manual comparison · shares (%)** starts at 20% per mechanism. All five entries must total 100. The manual row is a benchmark until you enable **Enforce shares in solution**. Enforcement fixes spend by mechanism and requires the full budget. A positive share for an absent mechanism may make the model infeasible.

#### Read the recommendation

Choose **Optimize Budget** after changing settings. Wait for the solver response. Check the status and gap first.

| Status | Meaning | Next action |
|---|---|---|
| Optimal | The solver met its configured optimality tolerance | Audit the operating assumptions and feasibility |
| Feasible · time limit | A feasible incumbent exists, with unresolved optimality | Record the gap and compare with a smaller scope |
| Infeasible | No eligible offer or no allocation meets the stated conditions | Inspect eligibility, group bounds, full-spend rules, caps and exclusions |
| Time limit reached | No usable incumbent was returned before the limit | Narrow the candidate set or simplify optional constraints |
| Failed or validation message | A configuration or numerical problem prevented a usable result | Read the diagnostic and correct inputs before relying on results |

Read spend, unallocated budget, profit, ROI, units and the objective-specific output. Inspect the ring and shift table. **Group opportunities by** changes the breakdown without re-solving. Use **campaign** to inspect individual placements, first and last marginal returns and unfunded reasons. The first marginal figure excludes the activation cost.

Choose **Compare strategies**. The Historical row preserves historical mechanism proportions on the selected funding base. Equal divides funds across represented mechanisms. Manual uses entered shares. Optimized is the solver's plan. Check **feasible** before quoting any improvement. The improvement column uses the chosen objective's units. The profit delta is always BDT.

The response chart stresses gross incremental contribution while holding spending and external losses fixed. Break-even response is the fraction of modeled gross contribution needed to cover those costs. Changing inputs and re-solving can select a different set of campaigns.

Choose **Save as Scenario** before leaving. **Explain with AI** opens the analyst. Remote processing still requires opt-in. **Export** opens the report selection.

### 10 Scenario Lab

![Scenario library and editable commercial assumptions](screenshots/09.png)

**Decision:** Which recommendation remains acceptable when assumptions or commercial priorities change?

| Task | Procedure |
|---|---|
| Create | Choose New scenario, set scope and inputs, recalculate, then Save as Scenario. |
| Duplicate | Choose Copy, give the copy a distinct name, then edit that copy to preserve the original. |
| Edit | Choose Edit. The saved scope, assumptions and recommendation load. Review the restored global filters. Change inputs and save to commit the updated snapshot. |
| Rename | Choose Rename and enter the new label. Use an objective and scope in the name. |
| Compare | Check up to four library entries. Read the ranked profit table and response curves. Expand the saved details for original versus selected inputs and the profit bridge. |
| Restore inputs | Use Defaults to clear the current planning configuration. Separately reset global filters when the scope must also return to the demo default. |
| Delete | Choose Delete and confirm. Export anything you need first. |

Scenario inputs trigger recalculation after a short pause. Use **Recalculate** to run explicitly and confirm the displayed result has refreshed. A saved scenario is a local snapshot. Its scope can differ from the current page or another selected scenario.

**Suggested four-way review**

1. Save the default profit plan.
2. Save the volume plan at the same budget.
3. Copy the profit plan and change Response to 80%.
4. Copy it again and raise Unit cost to 110%. Compare which plan still covers investment.

The highlighted leader is the one with the highest projected profit among selected snapshots. A different commercial objective may justify another choice. Compare budgets, forecast populations, loss assumptions and available units before interpreting the ranking.

### 11 Data Workspace

![Active dataset, generation controls and import area](screenshots/10.png)

**Decision:** Is the active dataset fit for the analysis?

Read the active source label, row counts and campaign start-date span. The product and territory counts describe master records. A small panel can include product records that have no observed campaign. Analytical capability depends on the linked observations.

- **Generate full dataset** uses a whole-number seed from 0 to 100,000,000. It creates another local simulated dataset and activates it after confirmation. The default seed is 73.
- **Restore demonstration data** reactivates the bundled path. Previously uploaded data and saved snapshots are not automatically deleted.
- **Import data** accepts a workbook or related files selected together. The next section walks through validation.
- **Templates and test datasets** links to individual files. **Import history** lists stored dataset labels. This list is informational. It is not a full version-management interface.

## Import a workbook or CSV collection

### Choose the correct files

| Goal | Files to select together |
|---|---|
| First practice import | [Small demo workbook](test_files/02_valid_datasets/small_demo_dataset.xlsx) |
| Study the full schema | [Populated workbook template](test_files/01_import_templates/complete_import_template.xlsx) |
| Test a known financial loss | [Revenue growth with profit decline](test_files/03_business_cases/02_revenue_growth_profit_decline.xlsx) |
| Test multi-file CSV | All seven CSV files in [02_valid_datasets](test_files/02_valid_datasets/), without an XLSX in the same batch |
| Test full-scale upload | [Compressed sales](test_files/07_large_dataset/large_sales_dataset.csv.gz) and [supporting workbook](test_files/07_large_dataset/supporting_master_data.xlsx) together. Keep the sales file compressed. |
| Test rejection | One file from [04_invalid_datasets](test_files/04_invalid_datasets/) per attempt |

### Prepare a seven-table panel

| Worksheet | Unique key | What must line up |
|---|---|---|
| `products` | `sku` | Every sales SKU and campaign product reference must resolve to a product. |
| `geography` | `districtId` | Every outlet district must have one parent division. |
| `outlets` | `outlet` | Assign the outlet to a single campaign and treatment or control arm. |
| `promotions` | `campaign` | One promoted product, one optional substitute, a valid period and approved economics. |
| `sales` | `transaction` | One daily outlet-SKU observation. Record zero sales explicitly. |
| `trade_spend` | `entry` | Each posting belongs to a campaign and a Fixed, Variable or Price category. |
| `experiments` | `campaign` and `outlet` | Pre and event means and the binary trial outcome correspond to the assigned outlet. |

Use the exact fields in [DATA_DICTIONARY.md](documentation/guides/DATA_DICTIONARY.md). Keep Excel tabs separate. CSV table recognition depends on column names. Use ISO dates such as `2026-06-08`, plain numeric cells and decimal fractions for rates. Convert workbook formulas to values before uploading. Use only BDT. A complete panel should contain comparable treatment and control observations before and during each event. Include follow-up days for dip analysis.

Prepare one market and channel per campaign. Restrict each assigned outlet's sales panel to the promoted SKU and its stated substitute. The engine groups every other SKU observed for that outlet into the related-product bucket. Loading an entire unrelated basket would distort substitution estimates.

### Validate before activation

1. Click the file chooser. For a CSV collection, use the system multi-select gesture to select the whole batch in one operation.
2. Choose **Preview & validate**. The server reads tables, checks the schema and verifies linked financial values. A successful preview creates a local copy. It does not switch the active pointer.
3. Review total, valid, invalid and warning rows. These counts span tables. They are not the number of sales transactions alone. Expand a table to see detected types and sample records.
4. Open **Column mapping** when your headers differ. Match each source field to its canonical name. Avoid mapping two source fields to one destination. Choose **Revalidate**.
5. For errors, inspect the table name, reason and source lines. The diagnostic lists up to 50 affected line numbers per condition. Correct the source and preview again. Keep the old dataset active until validation succeeds.
6. Choose **Confirm replacement** and accept the dataset switch. Verify the source label and counts. Check that campaign identifiers match the intended input.
7. Restore the demonstration panel when finished. Its filters, assumptions and scenarios are distinct from the imported dataset.

The server accepts requests up to 150,000,000 bytes and checks the expanded XLSX contents against 200,000,000 bytes. For large sales history prefer the compressed CSV pair. A standalone table may validate structurally with a warning. Campaign reporting requires linked data. The no-promotion edge case intentionally produces an empty campaign view.

## Ask PromoPilot Analyst

Open **Ask Analyst** in the header or campaign drawer. The [analyst view](screenshots/analyst.png) identifies the current scope, response mode and source. Choose a suggested question or enter your own. The local engine matches the question to available evidence. A campaign-focused request can explain a loss. A portfolio request can identify the profit leader or a channel with high retailer-incentive uplift.

| Ask | Prepare this context first |
|---|---|
| Why did revenue grow but profit fall? | Open the relevant campaign's drawer. Without a focus, the analyst prioritizes a large loss with positive incremental revenue. |
| Minimum uplift to break even | Select one campaign with positive baseline and viable unit margin. |
| Cannibalisation loss | Verify the counterfactual, window and attribution settings. |
| Most responsive channel | Include retailer-incentive campaigns in the scope. |
| Explain optimizer | Run an optimization and keep the result active. |
| Which scenario? | Select comparable saved snapshots in Scenario Lab. |
| Forecast limitations | Inspect the dates, error metrics and uncertainty on Demand & Uplift. |

**Optional remote configuration**

1. Copy [.env.example](.env.example) to a private file named `.env` in the project root.
2. Configure `AI_URL` with a compatible full chat completions URL, `AI_MODEL` and `AI_KEY`. Restart the application.
3. Read the consent checkbox before using it. The external request can include the question, filters, aggregate figures, up to three example campaign rows, assumptions and analytical context, selected scenario outputs, evidence and the current plan.
4. Enable the checkbox only when you have permission to send that information. Leaving it unchecked keeps the question local.
5. Check the mode printed with the response. The remote model can select an existing evidence key. The displayed statement comes from local calculations. A missing key, unusable answer or unavailable provider leaves a local response or a no-support message.

The analyst is a guided interpretation tool. It does not negotiate retailer terms, change budgets, retrain models from conversation or execute arbitrary data queries.

## Create and check reports

1. Confirm the active dataset, current and comparison dates, selected market, baseline, loss attribution and follow-up window.
2. Run the relevant page calculation. For a plan, press **Optimize Budget** after the last change. Save the plan and select up to four snapshots if comparison is required.
3. Choose **Export report** in the page header or **Export** in the optimizer. Choose **Excel workbook**, **Executive PDF** or **Editable PowerPoint**.
4. Open the browser download location. The generated files are named `PromoPilot.xlsx`, `PromoPilot.pdf` and `PromoPilot.pptx`. Rename them to preserve scope and date. The repository's `exports/` folder is not the browser's automatic destination.
5. Verify that spend and profit match the active scope. Inspect scenario names separately, because snapshots preserve their own filters.

| Format | Best use | What to check |
|---|---|---|
| [Sample Excel](test_files/08_sample_exports/sample_analytical_report.xlsx) | Detailed review and reconciliation | Executive Summary, Financial Reconciliation, Trade Spend, Budget Allocation and Assumptions. Check the Profit check formula against campaign profit. |
| [Sample PDF](test_files/08_sample_exports/sample_executive_report.pdf) | A six-page commercial review | Dataset label, dates, historic performance, proposed spend, limitations and comparison scope |
| [Sample PowerPoint](test_files/08_sample_exports/sample_management_presentation.pptx) | A twelve-slide editable presentation | Native text and chart data, scenario selection, offer assumptions and the distinction between historical and projected values |
| CSV from a table | A focused working extract | Selected columns and filtered rows. This is separate from the portfolio report. |

Export the workbook **while still on the relevant analytical page** for additional forecast, model comparison, price simulation or incentive-design sheets. A new page can clear temporary analytical context. The standard Experiment Results worksheet uses default Welch settings. Record any alternative test and confidence level separately. If no current plan is supplied, the report generator computes one from the submitted configuration or default settings. A generated recommendation therefore does not establish that someone approved it.

## Save, restore and protect your work

| Item | Location | Persistence |
|---|---|---|
| Demo panel | `data/demo/*.parquet` | Supplied files. Command-line regeneration replaces these files. |
| Validated upload or generated simulation | `data/<identifier>/` by default | Survives restart, including valid previews never activated. |
| Current dataset, history and saved scenarios | `data/state.db` by default | Shared by browser tabs using that server |
| Global filters and display format | Browser local storage | Specific to the browser profile and origin, including port |
| Current unsaved calculations | Browser and process memory | Can disappear on navigation, refresh or restart |
| Downloaded reports | Browser download directory | Independent copies containing selected business data |

**Backup procedure.** Stop the server. Copy the SQLite file and the complete dataset directories it references into a private backup location. Preserve any custom upload path. Keep the application version and seed with the backup. Store credentials separately. A scenario record alone cannot restore its source transactions.

**Recovery procedure.** With the application stopped, restore matching data and database files together. Preserve relative paths or the configured absolute locations. Start the application, verify the active dataset label, then inspect Scenario Lab. Reset browser filters if a valid dataset appears empty. Use the bundled restore action when you only need the original demo.

**Sharing procedure.** Use a reviewed release archive or a clean project copy. Never distribute the working virtual environment, private `.env`, SQLite database, uploaded panels or downloaded business reports indiscriminately. The packaging script includes everything in the demo and test-file directories that passes its exclusion rules. Keep those locations free of confidential material.

## Project directories and file reference

This tree describes the distributable project. Local runtime files are listed separately. Expand the file inventories below for direct links.

```text
TradeTracker/
├── releases/
│   ├── PromoPilot_Source.zip
│   └── PromoPilot_Test_Files.zip
└── PromoPilot/
    ├── README.md                  Installation, operations, user manual and inventory
    ├── PROJECT_REPORT.md          Complete commercial and technical report
    ├── .env.example               Optional configuration template
    ├── .gitignore                 Private and generated file exclusions
    ├── requirements.in            Direct package list
    ├── requirements.txt           Pinned installation environment
    ├── start.sh                   macOS and Linux startup
    ├── start.bat                  Windows startup
    ├── launch.py                  Optional browser opening and local server startup
    ├── app.py                     Flask routes, SQLite state and analyst routing
    ├── generate.py                Seeded simulation and Parquet writer
    ├── imports.py                 Workbook and CSV parser, schema and checks
    ├── engine.py                  Daily panels and counterfactual estimates
    ├── finance.py                 Campaign and portfolio financial calculations
    ├── models.py                  Forecast, price, retailer and experiment models
    ├── optimize.py                Allocation solver, comparisons and sensitivity
    ├── reports.py                 XLSX, PDF and PPTX production
    ├── fixtures.py                Populated input and edge-case generation
    ├── check_files.py             Individual file validation utility
    ├── samples.py                 Sample management exports
    ├── catalogue.py               Independent references and file index
    ├── inspect_ui.py              Browser screenshots and width checks
    ├── package_release.py         Builds and checks both distribution archives
    ├── data/
    │   └── demo/                  Seven bundled Parquet tables
    ├── static/
    │   ├── index.html             Page shell, navigation, dialog and script loading
    │   ├── style.css              Layout, controls, breakpoints and motion preferences
    │   ├── app.js                 Requests, navigation, global state, tables and charts
    │   ├── pages.js               Overview and five analytical pages
    │   ├── decisions.js           Decision pages, scenario library and data workspace
    │   ├── prism.js               WebGL 2 material, pointer interaction and animation controls
    │   ├── prism.webp             Static shader frame for fallback and reduced motion
    │   ├── geist.woff2            Local variable font for the interface
    │   ├── echarts.min.js         Local chart library
    │   ├── lucide.min.js          Local icon library
    │   ├── map.json               Simplified district boundaries and division labels
    │   └── bengali.ttf            Taka glyph for the browser and PDF generation
    ├── documentation/
    │   ├── guides/
    │   │   ├── ARCHITECTURE.md            Components, caching and geography provenance
    │   │   ├── DATA_DICTIONARY.md         Field types, keys and validation rules
    │   │   ├── METHODOLOGY.md             Calculation conventions and model assumptions
    │   │   ├── USER_GUIDE.md              Short page-by-page reference
    │   │   ├── INTERVIEW_GUIDE.md         Five-minute demonstration
    │   │   └── TEST_REPORT.md             Recorded verification and limitations
    │   ├── files.txt              Fixture generation manifest
    │   ├── geometry.py            Offline processing of supplied boundary downloads
    │   └── *-LICENSE             ECharts, Lucide, Geist, Noto and zrender notices
    ├── tests/
    │   ├── test_engine.py         Financial, statistical, forecasting and solver tests
    │   ├── test_io.py             Inputs, APIs, outputs and safety checks
    │   └── browser.py             Separate Playwright end-to-end journey
    ├── screenshots/               00.png through 10.png, mobile.png, plan.png and analyst.png
    ├── exports/                   Empty tracked folder with .gitkeep
    └── test_files/
        ├── README.md
        ├── TEST_FILE_INDEX.xlsx
        ├── 01_import_templates/
        ├── 02_valid_datasets/
        ├── 03_business_cases/
        ├── 04_invalid_datasets/
        ├── 05_edge_cases/
        ├── 06_expected_results/
        ├── 07_large_dataset/
        └── 08_sample_exports/
```

### Where to make a change

| Change | Start in | Check after editing |
|---|---|---|
| Adjust the simulated portfolio | [generate.py](generate.py) | Rebuild a separate demo copy, verify identities and rerun scale tests |
| Add an import field | [imports.py](imports.py) and [generate.py](generate.py) | The canonical column list comes from the demo Parquet schema. Update fixture generation and the dictionary too. |
| Change a financial definition | [finance.py](finance.py) | Reconcile worked cases, aggregate ratios, page definitions and workbook formulas |
| Change attribution or control trend | [engine.py](engine.py) | Verify campaign detail, aggregate totals, price regression inputs and optimizer candidates |
| Change model evaluation | [models.py](models.py) | Preserve chronological validation, recorded drivers and error definitions |
| Add a planning limit | [optimize.py](optimize.py) and [decisions.js](static/decisions.js) | Verify bounds, benchmark feasibility, saved snapshots and infeasible behavior |
| Change analyst behavior | [app.py](app.py) and [app.js](static/app.js) | Confirm explicit consent and that displayed metrics match calculated evidence |
| Change reports | [reports.py](reports.py) | Regenerate samples, open each format and run [output checks](tests/test_io.py) |
| Change the interface | [index.html](static/index.html), [style.css](static/style.css), [pages.js](static/pages.js) | Exercise all widths and the browser journey |

### Runtime files outside the release

`.venv/` contains installed dependencies. `__pycache__/`, `.pytest_cache/`, `.ruff_cache/` and `.coverage` are generated development artifacts. `data/state.db` and per-dataset directories contain persistent work. A private `.env` may contain credentials. The two ZIPs are written to `../releases/` outside the repository.

### Complete data, screenshot and test-file inventory

The demo contains seven linked binary tables. For ordinary inspection use the browser, the sample workbooks or the report export. The following inventories are generated from the files in this release.


<details>
<summary>Demo Parquet tables (7 files)</summary>

Folder · <code>data/demo/</code>

- [experiments.parquet](data/demo/experiments.parquet) · 201.1 KiB
- [geography.parquet](data/demo/geography.parquet) · 4.6 KiB
- [outlets.parquet](data/demo/outlets.parquet) · 232.2 KiB
- [products.parquet](data/demo/products.parquet) · 9.8 KiB
- [promotions.parquet](data/demo/promotions.parquet) · 50.9 KiB
- [sales.parquet](data/demo/sales.parquet) · 13,412.2 KiB
- [trade_spend.parquet](data/demo/trade_spend.parquet) · 33.9 KiB

</details>

<details>
<summary>Screen captures (14 files)</summary>

Folder · <code>screenshots/</code>

- [00.png](screenshots/00.png) · 340.5 KiB
- [01.png](screenshots/01.png) · 301.4 KiB
- [02.png](screenshots/02.png) · 277.1 KiB
- [03.png](screenshots/03.png) · 212.2 KiB
- [04.png](screenshots/04.png) · 193.8 KiB
- [05.png](screenshots/05.png) · 212.6 KiB
- [06.png](screenshots/06.png) · 300.8 KiB
- [07.png](screenshots/07.png) · 219.9 KiB
- [08.png](screenshots/08.png) · 344.4 KiB
- [09.png](screenshots/09.png) · 293.4 KiB
- [10.png](screenshots/10.png) · 227.7 KiB
- [analyst.png](screenshots/analyst.png) · 428.1 KiB
- [mobile.png](screenshots/mobile.png) · 114.6 KiB
- [plan.png](screenshots/plan.png) · 333.6 KiB

</details>

<details>
<summary>Reference files and notices (7 files)</summary>

Folder · <code>documentation/</code>

- [Geist-LICENSE](documentation/Geist-LICENSE) · 4.3 KiB
- [Noto-LICENSE](documentation/Noto-LICENSE) · 4.3 KiB
- [echarts-LICENSE](documentation/echarts-LICENSE) · 11.7 KiB
- [files.txt](documentation/files.txt) · 2.6 KiB
- [geometry.py](documentation/geometry.py) · 0.8 KiB
- [lucide-LICENSE](documentation/lucide-LICENSE) · 3.1 KiB
- [zrender-LICENSE](documentation/zrender-LICENSE) · 1.5 KiB

</details>

<details>
<summary>01 Import Templates (8 files)</summary>

Folder · <code>test_files/01_import_templates/</code>

- [complete_import_template.xlsx](test_files/01_import_templates/complete_import_template.xlsx) · 65.8 KiB
- [experiments_template.csv](test_files/01_import_templates/experiments_template.csv) · 0.6 KiB
- [geography_template.csv](test_files/01_import_templates/geography_template.csv) · 2.0 KiB
- [outlets_template.csv](test_files/01_import_templates/outlets_template.csv) · 0.7 KiB
- [products_template.csv](test_files/01_import_templates/products_template.csv) · 13.1 KiB
- [promotions_template.csv](test_files/01_import_templates/promotions_template.csv) · 0.4 KiB
- [sales_template.csv](test_files/01_import_templates/sales_template.csv) · 59.3 KiB
- [trade_spend_template.csv](test_files/01_import_templates/trade_spend_template.csv) · 0.3 KiB

</details>

<details>
<summary>02 Valid Datasets (10 files)</summary>

Folder · <code>test_files/02_valid_datasets/</code>

- [complete_business_dataset.xlsx](test_files/02_valid_datasets/complete_business_dataset.xlsx) · 2,009.9 KiB
- [experiments.csv](test_files/02_valid_datasets/experiments.csv) · 22.4 KiB
- [geography.csv](test_files/02_valid_datasets/geography.csv) · 2.0 KiB
- [medium_demo_dataset.xlsx](test_files/02_valid_datasets/medium_demo_dataset.xlsx) · 584.1 KiB
- [outlets.csv](test_files/02_valid_datasets/outlets.csv) · 31.7 KiB
- [products.csv](test_files/02_valid_datasets/products.csv) · 13.1 KiB
- [promotions.csv](test_files/02_valid_datasets/promotions.csv) · 13.7 KiB
- [sales.csv](test_files/02_valid_datasets/sales.csv) · 2,851.0 KiB
- [small_demo_dataset.xlsx](test_files/02_valid_datasets/small_demo_dataset.xlsx) · 113.2 KiB
- [trade_spend.csv](test_files/02_valid_datasets/trade_spend.csv) · 11.2 KiB

</details>

<details>
<summary>03 Business Cases (17 files)</summary>

Folder · <code>test_files/03_business_cases/</code>

- [01_profitable_promotion.xlsx](test_files/03_business_cases/01_profitable_promotion.xlsx) · 10.8 KiB
- [02_revenue_growth_profit_decline.xlsx](test_files/03_business_cases/02_revenue_growth_profit_decline.xlsx) · 10.8 KiB
- [03_high_cannibalisation.xlsx](test_files/03_business_cases/03_high_cannibalisation.xlsx) · 10.8 KiB
- [04_post_promotion_sales_dip.xlsx](test_files/03_business_cases/04_post_promotion_sales_dip.xlsx) · 10.8 KiB
- [05_price_elasticity.xlsx](test_files/03_business_cases/05_price_elasticity.xlsx) · 1,146.3 KiB
- [06_retailer_incentive_optimization.xlsx](test_files/03_business_cases/06_retailer_incentive_optimization.xlsx) · 1,146.3 KiB
- [07_channel_performance.xlsx](test_files/03_business_cases/07_channel_performance.xlsx) · 1,146.3 KiB
- [08_budget_overrun.xlsx](test_files/03_business_cases/08_budget_overrun.xlsx) · 10.8 KiB
- [09_break_even_analysis.xlsx](test_files/03_business_cases/09_break_even_analysis.xlsx) · 10.8 KiB
- [10_ab_testing_significant.xlsx](test_files/03_business_cases/10_ab_testing_significant.xlsx) · 131.1 KiB
- [11_ab_testing_insignificant.xlsx](test_files/03_business_cases/11_ab_testing_insignificant.xlsx) · 131.1 KiB
- [12_diminishing_returns.xlsx](test_files/03_business_cases/12_diminishing_returns.xlsx) · 1,146.3 KiB
- [13_budget_optimization.xlsx](test_files/03_business_cases/13_budget_optimization.xlsx) · 1,146.3 KiB
- [14_new_product_adoption.xlsx](test_files/03_business_cases/14_new_product_adoption.xlsx) · 1,146.3 KiB
- [15_market_penetration.xlsx](test_files/03_business_cases/15_market_penetration.xlsx) · 1,146.3 KiB
- [16_slow_moving_inventory.xlsx](test_files/03_business_cases/16_slow_moving_inventory.xlsx) · 1,146.3 KiB
- [17_overlapping_promotions.xlsx](test_files/03_business_cases/17_overlapping_promotions.xlsx) · 132.8 KiB

</details>

<details>
<summary>04 Invalid Datasets (12 files)</summary>

Folder · <code>test_files/04_invalid_datasets/</code>

- [duplicate_outlet_ids.csv](test_files/04_invalid_datasets/duplicate_outlet_ids.csv) · 0.2 KiB
- [duplicate_transactions.csv](test_files/04_invalid_datasets/duplicate_transactions.csv) · 0.7 KiB
- [empty_dataset.xlsx](test_files/04_invalid_datasets/empty_dataset.xlsx) · 10.2 KiB
- [inconsistent_financial_values.xlsx](test_files/04_invalid_datasets/inconsistent_financial_values.xlsx) · 10.8 KiB
- [incorrectly_formatted_currency.csv](test_files/04_invalid_datasets/incorrectly_formatted_currency.csv) · 0.7 KiB
- [invalid_campaign_periods.xlsx](test_files/04_invalid_datasets/invalid_campaign_periods.xlsx) · 10.8 KiB
- [invalid_dates.xlsx](test_files/04_invalid_datasets/invalid_dates.xlsx) · 10.7 KiB
- [invalid_discount_percentage.csv](test_files/04_invalid_datasets/invalid_discount_percentage.csv) · 0.3 KiB
- [invalid_sku_references.csv](test_files/04_invalid_datasets/invalid_sku_references.csv) · 0.7 KiB
- [missing_prices.csv](test_files/04_invalid_datasets/missing_prices.csv) · 0.6 KiB
- [missing_required_columns.xlsx](test_files/04_invalid_datasets/missing_required_columns.xlsx) · 10.7 KiB
- [negative_sales.csv](test_files/04_invalid_datasets/negative_sales.csv) · 0.7 KiB

</details>

<details>
<summary>05 Edge Cases (11 files)</summary>

Folder · <code>test_files/05_edge_cases/</code>

- [identical_product_prices.xlsx](test_files/05_edge_cases/identical_product_prices.xlsx) · 10.8 KiB
- [infeasible_budget_constraints.xlsx](test_files/05_edge_cases/infeasible_budget_constraints.xlsx) · 10.8 KiB
- [insufficient_experiment_sample.xlsx](test_files/05_edge_cases/insufficient_experiment_sample.xlsx) · 10.8 KiB
- [negative_contribution_margin.xlsx](test_files/05_edge_cases/negative_contribution_margin.xlsx) · 10.7 KiB
- [no_promotional_activity.xlsx](test_files/05_edge_cases/no_promotional_activity.xlsx) · 10.4 KiB
- [overlapping_evaluation_windows.xlsx](test_files/05_edge_cases/overlapping_evaluation_windows.xlsx) · 132.8 KiB
- [single_district_dataset.xlsx](test_files/05_edge_cases/single_district_dataset.xlsx) · 10.8 KiB
- [single_sku_dataset.xlsx](test_files/05_edge_cases/single_sku_dataset.xlsx) · 10.4 KiB
- [zero_available_budget.xlsx](test_files/05_edge_cases/zero_available_budget.xlsx) · 10.8 KiB
- [zero_baseline_sales.xlsx](test_files/05_edge_cases/zero_baseline_sales.xlsx) · 10.8 KiB
- [zero_trade_spend.xlsx](test_files/05_edge_cases/zero_trade_spend.xlsx) · 10.7 KiB

</details>

<details>
<summary>06 Expected Results (6 files)</summary>

Folder · <code>test_files/06_expected_results/</code>

- [expected_financial_results.json](test_files/06_expected_results/expected_financial_results.json) · 1.1 KiB
- [expected_financial_results.xlsx](test_files/06_expected_results/expected_financial_results.xlsx) · 5.9 KiB
- [expected_optimization_results.json](test_files/06_expected_results/expected_optimization_results.json) · 0.2 KiB
- [expected_statistical_results.json](test_files/06_expected_results/expected_statistical_results.json) · 0.3 KiB
- [expected_validation_errors.json](test_files/06_expected_results/expected_validation_errors.json) · 0.6 KiB
- [manual_calculation_examples.md](test_files/06_expected_results/manual_calculation_examples.md) · 0.8 KiB

</details>

<details>
<summary>07 Large Dataset (3 files)</summary>

Folder · <code>test_files/07_large_dataset/</code>

- [generation_configuration.json](test_files/07_large_dataset/generation_configuration.json) · 0.1 KiB
- [large_sales_dataset.csv.gz](test_files/07_large_dataset/large_sales_dataset.csv.gz) · 15,725.8 KiB
- [supporting_master_data.xlsx](test_files/07_large_dataset/supporting_master_data.xlsx) · 1,065.1 KiB

</details>

<details>
<summary>08 Sample Exports (3 files)</summary>

Folder · <code>test_files/08_sample_exports/</code>

- [sample_analytical_report.xlsx](test_files/08_sample_exports/sample_analytical_report.xlsx) · 379.1 KiB
- [sample_executive_report.pdf](test_files/08_sample_exports/sample_executive_report.pdf) · 10.6 KiB
- [sample_management_presentation.pptx](test_files/08_sample_exports/sample_management_presentation.pptx) · 98.1 KiB

</details>

## Rebuild and verify the project

Use the project root as the working directory. The commands below assume the virtual environment is activated. Run `. .venv/bin/activate` on macOS or Linux, or `.venv\Scripts\activate.bat` in Windows Command Prompt. Alternatively, substitute the full virtual-environment Python path for `python` in each command.

### Run the automated checks

```sh
python -m pytest -q --cov=finance --cov-report=term-missing
python -m playwright install chromium
python tests/browser.py
```

The first command runs the Python test suite. The coverage argument measures the statements in [finance.py](finance.py) only. The browser script starts a separate temporary server on port 5092 with a disposable database and upload directory. Keep that port free. The browser journey is a separate verification from the pytest count.

For narrower checks, run `python -m pytest -q tests/test_engine.py` for calculations or `python -m pytest -q tests/test_io.py` for imported files, API behavior and report reopening. Use `python check_files.py` to print per-file diagnostics for input folders 01–05. Expected errors in folder 04 are intentional.

To refresh the screenshots, leave a demo server on 5080 and run `python inspect_ui.py` in another activated terminal. It overwrites the screen captures and writes reduced previews under `/tmp`. Use the supplied screenshots on platforms without that path.

### Recreate demonstration data and physical examples

Use a clean working copy. Stop any server using that copy before replacing the demo panel. The commands overwrite generated files. A different seed can invalidate the example figures, saved comparisons and fixed regression expectations.

```sh
python generate.py 73
python fixtures.py
python samples.py
python catalogue.py
```

| Command | Reads | Writes |
|---|---|---|
| `generate.py 73` | Static district mapping and generation rules | Seven Parquet files under `data/demo/` |
| `fixtures.py` | File manifest, simulation functions and demo tables | Populated templates, valid cases, invalid files, edge cases and bulk pair |
| `samples.py` | Demo panel and default 2026 assumptions | Example workbook, PDF and editable slide deck |
| `catalogue.py` | Fixture directory, manual reference values and import checker | Expected results and `TEST_FILE_INDEX.xlsx` |

After regeneration rerun the tests. Verify that the full-scale sales CSV is still compressed and that the workbooks contain the expected sheet names. Refresh any documentation examples, screenshots or file sizes affected by your changes.

### Package a release

From a clean reviewed project directory, run `python package_release.py`. It overwrites the two ZIP archives in `../releases/` and checks compressed entries. A ZIP integrity check does not execute the application. Extract the source archive into a new folder, install dependencies, open Executive Overview and run an optimization to check the release independently.

## Troubleshooting

| Symptom | Likely explanation | What to do |
|---|---|---|
| Browser cannot connect | The server stopped, is still installing packages or uses a different port | Read the terminal output. Keep the process open and use its exact loopback URL. |
| Port already in use | Another process owns 5080 | Reuse the existing PromoPilot session if appropriate or choose a different PORT. |
| Python or pip cannot be found | The interpreter is missing or the launcher resolves to another version | Check `python3 --version` or `py -3.14 --version`. Use the explicit environment interpreter. |
| Dependency installation fails | Version mismatch, unavailable wheel, blocked network or insufficient permissions | Check the first failing package, Python version and writable location. Retry with a fresh environment in a new copy. |
| Wrong brand or period on launch | Browser filters persisted | Choose Filters → Reset all. Check the dataset label separately. |
| No matching campaigns | The filter intersection is empty, the dataset has no offers, or linked tables are missing | Reset filters, inspect counts in Data Workspace and load a complete workbook if necessary. |
| No comparison change | Previous denominator is zero, previous value is missing or the selected ID has no earlier campaign | Broaden product or campaign scope and set an explicit comparison period. |
| ROI is blank | Economic investment is zero or undefined | Read profit in BDT and verify the three ledger categories. |
| Required uplift is blank | No positive baseline or promotional unit margin | Check the price, cost and variable payout. Inspect break-even units separately. |
| Follow-up demand looks low | Observed follow-up is shorter than the requested window | Inspect observed days. December panels end on December 31, 2026. |
| Model says there are too few campaigns | Training or regression sample requirements are unmet | Restore the full demo for forecasting. Broaden the filtered scope for elasticity. |
| Trial result is inconclusive | Limited sample, small effect or wide variability | Check the interval and power before increasing rollout. |
| No incentive is affordable | Fixed rewards and eligible pool together exceed available funding | Revisit the pool, fixed payment and budget. Compare incremental-only payouts. |
| Optimizer returns zero | No beneficial opportunities survive the limits, or the budget is too small to activate one | Check the objective, observed investment, availability, minimum spend and ROI floor. |
| Optimizer reports infeasible | Minimums exceed budget, enforced shares reference missing groups, or required spend exceeds capacity | Remove the last rule, check the unrestricted result, then reintroduce rules individually. |
| Results changed after editing a scenario | Editing restored its saved global scope | Compare filters and absolute overrides before comparing plans. |
| Saved strategies appear missing | The active dataset or DB path changed | Check the active source and configured SQLite path. Restoring the bundled demo reopens its own library. |
| CSV recognized as the wrong table | Headers overlap another schema | Use template headers, check mappings or use a named multi-sheet workbook. |
| Workbook rejected for formulas | The importer requires values | Make a copy and paste computed values into the template. Preserve the source separately. |
| Duplicate daily exposure | More than one row represents an outlet, SKU and date | Consolidate to the required daily grain and reconcile quantities and net sales first. |
| Ledger mismatch | Fixed, variable or price totals differ from commercial inputs | Compare fixed amount, variable rate times actual units and gross less net to the corresponding postings. |
| Report omits a local simulation | The active page changed or the calculation did not complete | Return to that page, run the calculation and export the workbook there. |
| Download folder in the project is empty | Browser controls download location | Check browser downloads and the chosen system folder. |
| Analyst remains rule-based | No provider, consent missing, endpoint failure or unusable response | Check the mode label and configuration. Local calculations remain available. |

## Documentation and credits

| Document | Use |
|---|---|
| [PROJECT_REPORT.md](PROJECT_REPORT.md) | Detailed commercial analysis, all features, decision models, engineering, verification and limitations |
| [USER_GUIDE.md](documentation/guides/USER_GUIDE.md) | Concise desk reference for the eleven pages |
| [INTERVIEW_GUIDE.md](documentation/guides/INTERVIEW_GUIDE.md) | Timed presentation and commercial questions |
| [ARCHITECTURE.md](documentation/guides/ARCHITECTURE.md) | Runtime architecture, cache boundaries and geographic provenance |
| [DATA_DICTIONARY.md](documentation/guides/DATA_DICTIONARY.md) | Source fields, allowed values, keys and local state |
| [METHODOLOGY.md](documentation/guides/METHODOLOGY.md) | Definitions, model design, assumptions and solver formulation |
| [TEST_REPORT.md](documentation/guides/TEST_REPORT.md) | Measured checks, reported coverage and outstanding verification |
| [Test collection guide](test_files/README.md) | Which inputs should pass, fail or produce limited analytics |

The district geometry derives from Bangladesh Bureau of Statistics and OCHA ROAP data distributed through geoBoundaries under CC BY 3.0 IGO. See the [boundary provenance](documentation/guides/ARCHITECTURE.md#boundary-provenance) for transformations and attribution. Local third-party notices cover [ECharts](documentation/echarts-LICENSE), [zrender](documentation/zrender-LICENSE), [Lucide](documentation/lucide-LICENSE), [Geist](documentation/Geist-LICENSE) and [Noto](documentation/Noto-LICENSE). This prototype has no official corporate affiliation.
