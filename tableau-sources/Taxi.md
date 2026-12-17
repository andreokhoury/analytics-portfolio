# NYC Yellow Taxi Operations | January 2024

Where do pickup hours differ between weekdays and weekends? One row per active pickup date, hour and zone. Missing combinations have no accepted trips. Counts reflect recorded trips and cannot establish unmet demand. The warehouse excludes 105,353 rows using ordered date, zone, duration, distance and fare checks.

**72,756 rows** · 2,859,271 trips · $52,851,417.19 base fares. For a full-month daily average use 31 calendar days, or 23 weekdays and 8 weekend days separately. Active dates can give higher averages.

[NYC Taxi and Limousine Commission, January 2024 yellow trips and zone lookup](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) · [TLC field definitions](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf) · [DuckDB warehouse and validation](https://github.com/andreokhoury/cloud-warehouse)

## Field dictionary

| Field | Meaning and use |
|---|---|
| Pickup Date | Local pickup date in January 2024. |
| Weekday Name | Day of week from pickup date. |
| Day Type | Saturday and Sunday are weekends. Weekdays include holidays. |
| Hour Start | Local hour starting at the displayed time. Use as a discrete dimension. |
| Pickup Area | TLC borough or special area code. |
| Zone Key | Stable TLC location ID prefixed with Z-. |
| Pickup Zone | Lookup label. Use Zone Key to distinguish duplicate names. |
| Trips | Accepted trip count. Sum this field instead of counting rows. |
| Base Fares USD | Sum of fare_amount in dollars. Excludes tips, taxes and extras. |
| Daypart | Derived local six-hour band. Boundaries include the starting hour. |

## Tableau calculations

The source includes derived columns. These aggregate formulas adapt to filters and the dimensions in a view.

**Mean base fare (USD)**

~~~text
IF SUM([Trips]) > 0 THEN SUM([Base Fares USD]) / SUM([Trips]) END
~~~

**Pickups per active date**

~~~text
SUM([Trips]) / COUNTD([Pickup Date])
~~~

**Weekend trip share (%)**

~~~text
100 * SUM(IF [Day Type] = "Weekend" THEN [Trips] ELSE 0 END) / SUM([Trips])
~~~

