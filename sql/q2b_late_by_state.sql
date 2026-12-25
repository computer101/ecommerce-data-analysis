-- Q2b: Which states get the most late deliveries?
-- States with fewer than 500 delivered orders are left out: too small to trust.
SELECT
    c.customer_state AS state,
    COUNT(*) AS delivered_orders,
    ROUND(100.0 * AVG(
        CASE WHEN CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE)
             THEN 1 ELSE 0 END
    ), 1) AS late_pct
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
  AND NOT o.has_impossible_dates
GROUP BY 1
HAVING COUNT(*) >= 500
ORDER BY late_pct DESC, state;
