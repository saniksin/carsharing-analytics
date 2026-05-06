-- Лістинг 42. Кількість активних поїздок, задіяних авто та клієнтів зараз
SELECT COUNT(*)                   AS active_trips,
       COUNT(DISTINCT car_id)     AS active_cars,
       COUNT(DISTINCT client_id)  AS active_clients
FROM trips
WHERE status = 'in_progress';
