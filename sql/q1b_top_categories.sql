-- Q1b: Which 10 product categories bring the most money, and what share each?
-- Shares are of all delivered revenue, not only of the top 10.
WITH categories AS (
    SELECT
        p.product_category_name_english AS category,
        COUNT(*) AS items_sold,
        SUM(i.price) AS revenue
    FROM order_items i
    JOIN orders o ON o.order_id = i.order_id
    JOIN products p ON p.product_id = i.product_id
    WHERE o.order_status = 'delivered'
    GROUP BY 1
)
SELECT
    category,
    items_sold,
    ROUND(revenue, 2) AS revenue,
    ROUND(100.0 * revenue / SUM(revenue) OVER (), 1) AS revenue_pct,
    ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC) / SUM(revenue) OVER (), 1) AS running_pct
FROM categories
ORDER BY categories.revenue DESC
LIMIT 10;
