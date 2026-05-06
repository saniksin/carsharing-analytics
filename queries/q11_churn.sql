-- Лістинг 51. «Сплячі» клієнти — активні без поїздок > 60 днів
SELECT cl.client_id,
       cl.full_name,
       cl.email,
       last_trips.last_trip_date,
       last_trips.lifetime_trips,
       DATEDIFF(CURRENT_DATE, last_trips.last_trip_date) AS days_silent
FROM clients cl
JOIN (
    SELECT client_id,
           MAX(start_time)  AS last_trip_date,
           COUNT(trip_id)   AS lifetime_trips
    FROM trips
    WHERE status = 'completed'
    GROUP BY client_id
) last_trips ON last_trips.client_id = cl.client_id
WHERE cl.status = 'active'
  AND last_trips.last_trip_date < DATE_SUB(CURRENT_DATE, INTERVAL 60 DAY)
ORDER BY days_silent DESC;
