-- Лістинг 48. ROI кожного авто — виручка / витрати на ТО
SELECT c.car_id,
       c.license_plate,
       cm.name                                  AS model,
       COALESCE(rev.revenue, 0)                 AS revenue,
       COALESCE(maint.cost, 0)                  AS maintenance_cost,
       ROUND(
         COALESCE(rev.revenue, 0)
         / NULLIF(COALESCE(maint.cost, 0), 0),
         2
       )                                        AS roi
FROM cars c
JOIN car_models cm ON cm.model_id = c.model_id
LEFT JOIN (
    SELECT car_id, SUM(total_cost) AS revenue
    FROM trips
    WHERE status = 'completed'
    GROUP BY car_id
) rev   ON rev.car_id   = c.car_id
LEFT JOIN (
    SELECT car_id, SUM(cost) AS cost
    FROM maintenance
    GROUP BY car_id
) maint ON maint.car_id = c.car_id
ORDER BY roi DESC;
