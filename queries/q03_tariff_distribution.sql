-- Лістинг 43. Розподіл поїздок та виручки в розрізі тарифних категорій
SELECT tc.name             AS tariff_category,
       COUNT(t.trip_id)    AS trips_count,
       ROUND(SUM(t.total_cost), 2)  AS revenue,
       ROUND(AVG(t.total_cost), 2)  AS avg_check
FROM trips t
JOIN cars              c  ON c.car_id      = t.car_id
JOIN tariffs           tr ON tr.tariff_id  = c.tariff_id
JOIN tariff_categories tc ON tc.category_id = tr.category_id
WHERE t.status = 'completed'
GROUP BY tc.category_id, tc.name
ORDER BY revenue DESC;
