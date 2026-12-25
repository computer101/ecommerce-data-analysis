-- Q4: How many orders does each real customer place?
-- customer_unique_id is the person. customer_id is new for every order.
-- Delivered orders only. Repeat rate = 100 minus customers_pct in the first row.
WITH people AS (
    SELECT
        customer_unique_id,
        COUNT(*) AS orders_per_customer
    FROM order_summary
    WHERE order_status = 'delivered'
    GROUP BY 1
)
SELECT
    orders_per_customer,
    COUNT(*) AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS customers_pct
FROM people
GROUP BY 1
ORDER BY 1;
