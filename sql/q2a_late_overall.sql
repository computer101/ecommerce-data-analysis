-- Q2a: Out of all delivered orders, what % arrived after the promised date?
-- Late = delivered on a later calendar day than promised.
-- Orders with a missing or impossible delivery date have no is_late value and are left out.
SELECT
    COUNT(*) AS delivered_orders,
    COUNT(CASE WHEN is_late THEN 1 END) AS late_orders,
    ROUND(100.0 * AVG(CASE WHEN is_late THEN 1 ELSE 0 END), 1) AS late_pct,
    ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM order_summary
WHERE order_status = 'delivered'
  AND is_late IS NOT NULL;
