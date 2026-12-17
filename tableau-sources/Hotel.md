# Hotel Sales and Inventory | 2025 simulation

Which categories need a replenishment review? One row per product per calendar day, including zero sales. Simulated hotel market. Empty shelves at close do not measure lost sales. No employer records.

**58,400 rows** · 160 products × 365 days · $929,115.20 net sales · $437,045.53 gross profit

[Python simulation, generate_hotel, seed 73057](https://github.com/andreokhoury/analytics-portfolio/blob/main/build_portfolio.py) · [SQL checks](https://github.com/andreokhoury/analytics-portfolio/blob/main/02_inventory.sql) · [BI pipeline](https://github.com/andreokhoury/business-intelligence-pipeline)

## Field dictionary

| Field | Meaning and use |
|---|---|
| Sales Date | Trading date in 2025. |
| SKU | Product key. Use as a dimension. |
| Product | Fictional product label. |
| Category | Product family. |
| Available Units | Stock after replenishment and before sales. Snapshot, avoid summing over time. |
| Closing Units | Stock remaining at close. Compare on a single date. |
| Sales Lines | Count of receipt lines, not unique transactions. |
| Units Sold | Units purchased. Sum across dates and products. |
| Net Sales USD | Gross sales less discounts in dollars. Sum. |
| Gross Profit USD | Net sales less product cost. Sum. |
| Product Cost USD | Derived as net sales minus gross profit. Sum. |
| Empty Flag | 1 if closing units equal zero, otherwise 0. Average for the empty share. |
| Closing Status | Derived label for the closing stock flag. |

## Tableau calculations

The source includes derived columns. These aggregate formulas adapt to filters and the dimensions in a view.

**Gross margin (%)**

~~~text
IF SUM([Net Sales USD]) > 0 THEN 100 * SUM([Gross Profit USD]) / SUM([Net Sales USD]) END
~~~

**Empty SKU-days (%)**

~~~text
100 * AVG([Empty Flag])
~~~

**Net sales per unit (USD)**

~~~text
IF SUM([Units Sold]) > 0 THEN SUM([Net Sales USD]) / SUM([Units Sold]) END
~~~

