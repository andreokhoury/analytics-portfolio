-- Hotel inventory. Compare margin and availability at close by category.
SELECT category, COUNT(DISTINCT sku_id) AS skus, SUM(units_sold) AS units_sold,
       ROUND(SUM(net_revenue_cents) / 100.0, 2) AS net_revenue_usd,
       ROUND(SUM(gross_profit_cents) / 100.0, 2) AS gross_profit_usd,
       ROUND(100.0 * SUM(out_at_close) / COUNT(*), 1) AS sku_days_out_at_close_pct
FROM hotel_sku_day
GROUP BY category
ORDER BY gross_profit_usd DESC;
