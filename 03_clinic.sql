-- Clinic appointment access. Cancellations have their own denominator.
SELECT clinic, lead_time_band, COUNT(*) AS bookings, AVG(lead_days) AS mean_lead_days,
       SUM(no_show) AS no_shows, SUM(evaluated_for_no_show) AS completed_or_no_show,
       ROUND(100.0 * SUM(no_show) / NULLIF(SUM(evaluated_for_no_show), 0), 1) AS no_show_pct,
       ROUND(100.0 * SUM(cancelled) / COUNT(*), 1) AS cancellation_pct
FROM clinic_booking_metrics
GROUP BY clinic, lead_time_band
ORDER BY clinic, MIN(lead_days);
