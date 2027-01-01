# Data dictionary

Use the exact worksheet names below and the header row in the templates. Keys are unique and non-null. ISO dates have no time component. Numeric IDs use integers by default. String IDs are case-sensitive. Measures use BDT, physical units, days or decimal fractions as indicated. Counts and prices are nonnegative, with positive standard prices. Blank exposure and related fields mean none. Empty campaign assignments are reserved for non-promotional panels. Other standard fields are required. Use values only. Optional currency must be BDT.

## products

|Field|Meaning and type|
|---|---|
|sku|Text primary key|
|brandId, brand|Integer brand identifier and display name|
|category|Personal care, Hair care, Home care, Food & beverages, Oral care or Hygiene|
|product, variant, pack|Name, variant and pack description, text|
|price, cost|Standard price and variable manufacturing cost in BDT per unit. Standard contribution is price minus cost|
|launch, status|Launch date and lifecycle label|

## geography

districtId is the integer key. district is the English district name. divisionId and division identify its parent. urban is a simulated urban share in [0,1]. See ARCHITECTURE for the source and corrections.

## outlets

outlet is the assignment key. districtId links geography. channel is General Trade, Modern Trade, Wholesale, E-commerce or Convenience Stores. size is a positive relative sales intensity. area is Urban or Rural. campaign links promotions. arm is Treatment or Control. Each outlet belongs to a single panel. The assignment defines eligible outlets, channel and district for its campaign.

## promotions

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

## sales

transaction is the primary key. date, outlet and sku are a unique daily observation, with foreign keys to outlets and products. units is a whole count including zero. price and realized are list and realized unit BDT, with realized no greater than price. cost is variable BDT per unit. gross and net equal units times the respective prices. exposure contains the campaign key only on treatment sales of the promoted product inside the offer period. Other rows provide pre, control, post or related-product observations. Zero demand requires an explicit zero row.

## trade_spend

entry is the text key. campaign is the foreign key, date is posting date. kind is Fixed, Variable or Price. amount is nonnegative posted BDT. Fixed and Variable are separate expenses. Price is included in net sales. Entries are assigned wholly to their campaign. Cross-checks allow half a paisa plus floating-point tolerance.

## experiments

campaign and outlet form the composite key, joined to the assignment arm. pre and post are daily mean units before and during the campaign. trial is an observed binary trial indicator. The campaign is the experiment identifier. Sample size is the count of assignment units per arm. Paired measurements compare the same outlet over time.

## Local state and derived records

SQLite history(path, name) keys each activated dataset by its local path. active(path) stores one current path. scenarios(id, path, name, body) uses a UUID key, dataset link, display text and JSON containing filters, config and plan. Filters store start-date ranges, dimension arrays, benchmark flag, attribution fraction and post window. Config contains the objective, BDT budget, optional bounds, manual percentages and response multipliers. Plan contains solver status, active and binding limits, gap, allocation rows, strategy totals and sensitivity points. See METHODOLOGY for derived financial fields. Undefined ratios are null and displayed as a dash.
