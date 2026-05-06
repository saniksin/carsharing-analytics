-- Лістинг 49. Lifetime Value (LTV) кожного клієнта
SELECT cl.client_id,
       cl.full_name,
       MIN(p.paid_at)                              AS first_payment,
       MAX(p.paid_at)                              AS last_payment,
       COUNT(p.payment_id)                         AS payments_count,
       ROUND(SUM(p.amount), 2)                     AS lifetime_value
FROM clients cl
JOIN payments p ON p.client_id = cl.client_id
WHERE p.status = 'success'
  AND p.payment_type IN ('trip', 'fine')
GROUP BY cl.client_id, cl.full_name
ORDER BY lifetime_value DESC
LIMIT 100;
