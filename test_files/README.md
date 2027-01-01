# Physical validation collection

Start in Data Workspace. Select one workbook, or select related CSVs together. Click Preview & validate, check mappings, then confirm replacement. Reset filters if needed. Restore demonstration data when finished. TEST_FILE_INDEX.xlsx identifies each file, purpose and expected result.

- **01_import_templates** contains a populated workbook and its seven CSV equivalents. Preserve the headers when adapting them. Use BDT, real dates, decimal discount fractions and one row per outlet, SKU and day.
- **02_valid_datasets** contains standalone small, medium and complete-panel workbooks. Select the seven CSVs together for their equivalent linked dataset. Complete business data here is a smaller seven-table sample. The full history is in folder 07. A partial table can be validated separately but cannot support all pages.
- **03_business_cases** contains 17 standalone workbooks. Use the first four with matched controls and full loss attribution. Check the campaign detail against folder 06. Cases 05–09 cover relative price response, retailer terms, channel mix, overspend and break-even. In 10 and 11 use Welch at 95%. In 12–16 vary budget and objective. In 17 three promotions run concurrently on different outlet panels. Verify that the ledger sums once.
- **04_invalid_datasets** must all fail. Upload each individually. Inspect errors before downloading the report. The orphan SKU fixture is checked against the demo product list when uploaded on its own.
- **05_edge_cases** should import. Expect undefined ratios, unavailable regression or tests when variation or sample size is insufficient, an empty promotional view without exposure, no finite break-even on a negative margin, or zero funding. For infeasible constraints enable full spend with the included minimum. The overlapping windows use separate outlets.
- **06_expected_results** contains independent reference arithmetic and a Student t table comparison. The simple linear allocation uses three continuously divisible offers with no activation charges. These are references for tests, not uploads.
- **07_large_dataset** requires selecting large_sales_dataset.csv.gz and supporting_master_data.xlsx together. Leave the gzip file compressed. generation_configuration.json records the seed and dimensions.
- **08_sample_exports** contains native management reports from the simulated 2026 selection. Open these directly in compatible report viewers. They are not import templates.

The application test suite checks linked inputs and the reference results. The file index reports the validation performed by catalogue.py. Index entries marked Reference are supporting documents or bulk files tested separately.
