-- Q3a: Do late orders get worse star ratings?
-- Some orders have several reviews. Only the newest one counts.
WITH numbered_reviews AS (
    SELECT
        order_id,
        review_score,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY review_answer_timestamp DESC, review_id) AS rn
    FROM order_reviews
)
SELECT
    CASE WHEN s.is_late THEN 'late' ELSE 'on_time' END AS delivery,
    COUNT(*) AS reviewed_orders,
    ROUND(AVG(r.review_score), 2) AS avg_rating,
    ROUND(100.0 * AVG(CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END), 1) AS low_rating_pct
FROM order_summary s
JOIN numbered_reviews r ON r.order_id = s.order_id AND r.rn = 1
WHERE s.order_status = 'delivered'
  AND s.is_late IS NOT NULL
GROUP BY 1
ORDER BY 1;
