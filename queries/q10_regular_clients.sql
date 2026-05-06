-- Лістинг 50. Регулярні клієнти — 5+ поїздок за 60 днів
SELECT cl.client_id,
       cl.full_name,
       COUNT(t.trip_id)                            AS trips_60d,
       ROUND(SUM(t.total_cost), 2)                 AS revenue_60d,
       ROUND(AVG(t.total_cost), 2)                 AS avg_check,
       ROUND(AVG(t.duration_min), 1)               AS avg_duration_min
FROM clients cl
JOIN trips t ON t.client_id = cl.client_id
WHERE t.status     = 'completed'
  AND t.start_time >= DATE_SUB(CURRENT_DATE, INTERVAL 60 DAY)
GROUP BY cl.client_id, cl.full_name
HAVING COUNT(t.trip_id) >= 5
ORDER BY trips_60d DESC, revenue_60d DESC;
