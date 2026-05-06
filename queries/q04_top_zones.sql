-- Лістинг 44. ТОП-10 парковальних зон за стартами поїздок (30 днів)
SELECT pz.zone_id,
       pz.name                       AS zone_name,
       pz.zone_type,
       COUNT(t.trip_id)              AS starts_count,
       ROUND(AVG(t.duration_min), 1) AS avg_duration_min,
       ROUND(SUM(t.total_cost), 2)   AS revenue
FROM parking_zones pz
JOIN trips t ON t.start_zone_id = pz.zone_id
WHERE t.start_time >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
  AND t.status = 'completed'
GROUP BY pz.zone_id, pz.name, pz.zone_type
ORDER BY starts_count DESC
LIMIT 10;
