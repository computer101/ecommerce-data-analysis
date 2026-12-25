-- Q6: How much money sits in orders that were late and got 1-2 stars?
-- Share of all delivered revenue. Only the newest review of an order counts.
WITH numbered_reviews AS (
    SELECT
        order_id,
        review_score,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY review_answer_timestamp DESC, review_id) AS rn
    FROM order_reviews
)
SELECT
    COUNT(CASE WHEN s.is_late AND r.review_score <= 2 THEN 1 END) AS at_risk_orders,
    ROUND(SUM(CASE WHEN s.is_late AND r.review_score <= 2 THEN s.price_total ELSE 0 END), 2) AS at_risk_revenue,
    ROUND(SUM(s.price_total), 2) AS total_revenue,
    ROUND(100.0 * SUM(CASE WHEN s.is_late AND r.review_score <= 2 THEN s.price_total ELSE 0 END) / SUM(s.price_total), 2) AS at_risk_pct
FROM order_summary s
LEFT JOIN numbered_reviews r ON r.order_id = s.order_id AND r.rn = 1
WHERE s.order_status = 'delivered';
