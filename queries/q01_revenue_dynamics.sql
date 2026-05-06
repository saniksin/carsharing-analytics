-- Лістинг 41. Динаміка виручки за 90 днів з підсумками через WITH ROLLUP
SELECT YEAR(end_time)  AS y,
       MONTH(end_time) AS m,
       DATE(end_time)  AS d,
       COUNT(trip_id)  AS trips_count,
       ROUND(SUM(total_cost), 2) AS revenue
FROM trips
WHERE status = 'completed'
  AND end_time >= DATE_SUB(CURRENT_DATE, INTERVAL 90 DAY)
GROUP BY YEAR(end_time), MONTH(end_time), DATE(end_time) WITH ROLLUP
ORDER BY y, m, d;
