-- Creator performance. Compare hooks within distribution and duration groups.
SELECT distribution, duration_band, hook_type, COUNT(*) AS fully_observed_posts,
       SUM(impressions) AS impressions, SUM(starts) AS starts,
       ROUND(100.0 * SUM(starts) / NULLIF(SUM(impressions), 0), 1) AS start_pct,
       ROUND(100.0 * SUM(completes) / NULLIF(SUM(starts), 0), 1) AS completion_pct,
       ROUND(1000.0 * SUM(follows) / NULLIF(SUM(starts), 0), 1) AS follows_per_1000_starts
FROM creator_first_week
GROUP BY distribution, duration_band, hook_type
ORDER BY distribution, duration_band, start_pct DESC;
