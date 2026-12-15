-- Index levels and percentage changes answer different questions.
WITH ranked AS (
    SELECT market, as_of, ROUND(value) AS zhvi_usd,
           ROUND(100 * growth, 1) AS annual_pct,
           RANK() OVER (ORDER BY growth DESC) AS growth_rank,
           RANK() OVER (ORDER BY value DESC) AS level_rank
    FROM metro WHERE snapshot = 'Latest metro'
)
SELECT * FROM ranked ORDER BY growth_rank;
