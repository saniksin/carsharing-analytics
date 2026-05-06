-- Лістинг 46. Утилізація автопарку за 30 днів — частка часу в активних поїздках
SELECT c.car_id,
       c.license_plate,
       cm.name                                          AS model,
       COALESCE(SUM(t.duration_min), 0)                 AS minutes_in_trips,
       30 * 24 * 60                                     AS period_minutes,
       ROUND(
         COALESCE(SUM(t.duration_min), 0) / (30 * 24 * 60) * 100,
         2
       )                                                AS utilization_pct
FROM cars c
JOIN car_models cm ON cm.model_id = c.model_id
LEFT JOIN trips t
       ON t.car_id    = c.car_id
      AND t.status    = 'completed'
      AND t.start_time >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
GROUP BY c.car_id, c.license_plate, cm.name
ORDER BY utilization_pct DESC;
