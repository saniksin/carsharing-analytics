-- Лістинг 45. Середній чек і тривалість за типом дня (буднії/вихідні), 30 днів
SELECT CASE
         WHEN DAYOFWEEK(start_time) IN (1, 7) THEN 'weekend'
         ELSE 'weekday'
       END                              AS day_type,
       COUNT(trip_id)                   AS trips_count,
       ROUND(AVG(total_cost), 2)        AS avg_check,
       ROUND(AVG(duration_min), 1)      AS avg_duration_min,
       ROUND(AVG(distance_km), 2)       AS avg_distance_km
FROM trips
WHERE status     = 'completed'
  AND start_time >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
GROUP BY day_type;
