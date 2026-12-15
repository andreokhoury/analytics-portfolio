-- Product activation. Compare fully observed groups with and without day-0-to-6 activation.
SELECT acquisition_channel, device, activated_d0_d6, SUM(eligible_accounts) AS eligible_accounts,
       SUM(retained_accounts) AS retained_accounts,
       ROUND(100.0 * SUM(retained_accounts) / NULLIF(SUM(eligible_accounts), 0), 1) AS day_28_to_34_retention_pct
FROM product_activation_retention
GROUP BY acquisition_channel, device, activated_d0_d6
ORDER BY acquisition_channel, device, activated_d0_d6 DESC;
