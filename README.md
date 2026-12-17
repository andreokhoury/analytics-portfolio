# Analytics portfolio

[Explore the Tableau dashboards](https://public.tableau.com/app/profile/andre.khoury/vizzes) · [Run the analysis](#reproduce-the-results) · [Review the data model](portfolio.sql) · [Data dictionaries](#tableau-data-sources)

I use SQL and Python to compare outcomes, check data quality and build Tableau dashboards for product and operations decisions. These seven projects show how I choose a comparison, check the numbers and decide what to investigate next.

## Project index

| Dashboard | Decision and evidence | Code |
|---|---|---|
| [01 · AI prompt evaluation](https://public.tableau.com/views/AIPromptEvaluation/ReleaseOverview) | **Hold the rollout.** Across 600 paired cases the pass rate rose 4 percentage points, but policy lookup fell 6 points. Review the 15 policy regressions before retesting. | [Paired comparison](01_prompt.sql) |
| [02 · Hotel sales and inventory](https://public.tableau.com/views/HotelSalesandInventory/MarketOverview) | **Test beverage replenishment.** Beverages ended out of stock on 27.6% of SKU-days versus 9.0% for snacks. A closing balance cannot measure lost sales. | [Margin and availability](02_inventory.sql) |
| [03 · Clinic access](https://public.tableau.com/views/ClinicAccessandNo-Shows/OperationsOverview) | **Review long booking windows.** At West Clinic the no-show rate was 26.1% for waits of 22+ days and 16.2% for 0–7 days. Cancellations have a separate denominator. | [SQL](03_clinic.sql) · [Python model](evaluate_no_show.py) |
| [04 · Product activation](https://public.tableau.com/views/ProductActivationandRetention/ProductActivationandRetention) | **Test mobile onboarding.** Among organic mobile signups, 50.8% of activated accounts returned on days 28–34 versus 19.6% of others. The association alone cannot establish cause. | [Cohort analysis](04_retention.sql) |
| [05 · Creator analytics](https://public.tableau.com/views/Short-FormCreatorAnalytics/Short-FormCreatorAnalytics) | **Test two openings.** Among organic 16–30 second videos, result-first hooks led on starts per impression (48.9%) and demos on completions per start (40.4%). Hold topic and length constant. | [Seven-day metrics](05_creator.sql) |
| [06 · Zillow home values](https://public.tableau.com/views/ZillowHomeValuesbyMetro/ZillowHomeValuesbyMetro) | **Separate price from growth.** In February 2024 Boston led annual growth at 8.1% among the ten largest metros by source rank. Los Angeles had the highest index value. | [Window rankings](06_metro.sql) |
| [07 · Campus phone usage](https://public.tableau.com/views/CampusPhoneUsageandCoverage/CampusPhoneUsageandCoverage) | **Audit department mapping.** Of 2,513,790 source records, 78.6% lacked department attribution. Use campus totals until coverage improves. | [Weighted coverage](07_campus.sql) |

## Tableau data sources

[Explore all three sources on Tableau Public](https://public.tableau.com/app/profile/andre.khoury/datasources). Each data dictionary includes field definitions, source notes and three Tableau calculations.

| Data dictionary | Coverage | What to investigate |
| --- | --- | --- |
| [AI prompt evaluation](https://github.com/andreokhoury/analytics-portfolio/blob/main/tableau-sources/Prompt.md) | 600 simulated case pairs | Which responses went from passing to failing despite the overall gain in pass rate? |
| [Hotel sales and inventory](https://github.com/andreokhoury/analytics-portfolio/blob/main/tableau-sources/Hotel.md) | 160 products tracked daily in a 2025 simulation | Which high-margin products most often ended the day out of stock? |
| [NYC yellow taxi operations](https://github.com/andreokhoury/analytics-portfolio/blob/main/tableau-sources/Taxi.md) | 2.86 million trips from NYC TLC public records, January 2024 | How do pickup volume and average base fare vary by hour and zone? |

Each taxi row represents an active combination of date, hour and pickup zone. To calculate the mean base fare across zones, divide total base fares by total trips so busy zones carry their share of the weight.

## Two methods worth inspecting

**Preventing duplicate sales.** In [the SQL views](portfolio.sql), I aggregate transaction lines by date and SKU before joining inventory. The [Python checks](build_portfolio.py) reconcile revenue to the transaction table and verify inventory movement across 58,400 SKU-days.

**Testing a model on later visits.** The [clinic model](evaluate_no_show.py) estimates smoothed no-show rates by lead time, time of day and reminder status. It can only be used after reminder status is known. January–September 2025 supplied 7,841 training visits. October–December supplied 2,692 holdout visits.

| Holdout measure | Result | Interpretation |
|---|---:|---|
| AUROC | 0.634 | Modest ability to rank risk |
| Brier score | 0.1227 | Slight improvement over the constant-rate baseline of 0.1267 |
| Mean predicted vs observed | 16.8% vs 14.8% | Predictions ran high in every risk band. Check calibration before operational use. |

## Reproduce the results

From a local copy of this repository, run the following with Python 3.10+ and its standard library.

~~~sh
python run.py
~~~

[run.py](run.py) rebuilds the SQLite database and writes seven numbered result CSVs under `output/`. It also exports the simulated source tables and clinic holdout predictions. Rerunning replaces generated outputs. Open `output/career_portfolio.sqlite` in a SQLite client to run any numbered query individually.

## Data and limitations

- **01–05** use synthetic data generated with a fixed seed. These are independent demonstrations. They do not report employer results, patient records or actual model benchmarks.
- **06** uses a historical [Zillow Research](https://www.zillow.com/research/data/) Home Value Index extract. [metro.csv](metro.csv) contains selected December observations and the February 2024 snapshot. Annual change uses the same month a year earlier in the original monthly series.
- **07** uses [72 anonymized monthly aggregates](campus.csv) covering April–December 2023. No call-level records, phone numbers or department names are included.
- [Snapshot preparation](prepare_snapshots.py) documents the original transformations for 06 and 07. The two numbered SQL queries reproduce the comparisons from the published extracts. The original workbooks are excluded.
- I used AI assistance to develop the simulations, code and dashboard materials. The checks in the repository make the analytical results reproducible.
