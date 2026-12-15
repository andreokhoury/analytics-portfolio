-- Run each SELECT separately in SQLite using career_portfolio.sqlite.

-- AI evaluation. Compare the same test cases across versions.
SELECT intent, COUNT(*) AS paired_cases,
       ROUND(100.0 * AVG(baseline_pass), 1) AS baseline_pass_pct,
       ROUND(100.0 * AVG(candidate_pass), 1) AS candidate_pass_pct,
       ROUND(100.0 * AVG(pass_change), 1) AS pass_change_pp,
       SUM(CASE WHEN paired_outcome = 'Regressed' THEN 1 ELSE 0 END) AS regressions,
       ROUND(AVG(candidate_latency_ms - baseline_latency_ms)) AS extra_latency_ms,
       ROUND(AVG(candidate_cost_microusd - baseline_cost_microusd) / 1000.0, 2) AS extra_usd_per_1000
FROM ai_prompt_pairs
GROUP BY intent
ORDER BY pass_change_pp;
