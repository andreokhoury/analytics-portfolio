-- Weight the missing share by records, not by department or month.
SELECT quarter, SUM(records) AS source_rows, ROUND(SUM(minutes)) AS minutes,
       ROUND(100.0 * SUM(unmapped) / SUM(records), 1) AS unmapped_pct,
       ROUND(SUM(minutes) / SUM(records), 2) AS minutes_per_record
FROM campus GROUP BY quarter ORDER BY quarter;
