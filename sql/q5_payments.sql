-- Q5: How do people pay, and how big are their orders?
-- An order can be paid in several ways. It is counted once, under the type that paid the most.
-- Order value = everything paid for the order, including freight.
WITH paid_by_type AS (
    SELECT
        order_id,
        payment_type,
        SUM(payment_value) AS paid
    FROM order_payments
    GROUP BY 1, 2
),
ranked_types AS (
    SELECT
        order_id,
        payment_type,
        SUM(paid) OVER (PARTITION BY order_id) AS order_value,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY paid DESC, payment_type) AS rn
    FROM paid_by_type
)
SELECT
    t.payment_type,
    COUNT(*) AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS orders_pct,
    ROUND(AVG(t.order_value), 2) AS mean_order_value,
    ROUND(MEDIAN(t.order_value), 2) AS median_order_value
FROM ranked_types t
JOIN orders o ON o.order_id = t.order_id
WHERE t.rn = 1
  AND o.order_status = 'delivered'
GROUP BY 1
ORDER BY orders DESC;
