-- Q1a: How much money did we make each month, and how much did it grow?
-- Revenue = item prices without freight, delivered orders only.
WITH monthly AS (
    SELECT
        order_month AS month,
        COUNT(*) AS orders,
        SUM(price_total) AS revenue
    FROM order_summary
    WHERE order_status = 'delivered'
      AND order_month BETWEEN DATE '2017-01-01' AND DATE '2018-08-01'
    GROUP BY 1
)
SELECT
    month,
    orders,
    ROUND(revenue, 2) AS revenue,
    ROUND(100.0 * (revenue / LAG(revenue) OVER (ORDER BY month) - 1), 1) AS growth_pct
FROM monthly
ORDER BY month;
