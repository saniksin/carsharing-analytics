-- Лістинг 47. Частотність ТО у розрізі моделей (180 днів)
SELECT b.name                                      AS brand,
       cm.name                                     AS model,
       COUNT(DISTINCT c.car_id)                    AS cars_in_fleet,
       COUNT(m.maintenance_id)                     AS maintenance_records,
       ROUND(
         COUNT(m.maintenance_id) * 1.0
         / NULLIF(COUNT(DISTINCT c.car_id), 0),
         2
       )                                           AS maint_per_car
FROM car_models cm
JOIN brands b ON b.brand_id = cm.brand_id
LEFT JOIN cars        c ON c.model_id = cm.model_id
LEFT JOIN maintenance m ON m.car_id   = c.car_id
                       AND m.start_date >= DATE_SUB(CURRENT_DATE, INTERVAL 180 DAY)
GROUP BY b.brand_id, b.name, cm.model_id, cm.name
ORDER BY maint_per_car DESC, maintenance_records DESC;
