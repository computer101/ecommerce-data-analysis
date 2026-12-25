-- Q3b: Does the rating keep dropping the later it is?
-- Days late are calendar days after the promised date. Only the newest review of an order counts.
WITH numbered_reviews AS (
    SELECT
        order_id,
        review_score,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY review_answer_timestamp DESC, review_id) AS rn
    FROM order_reviews
),
deliveries AS (
    SELECT
        s.order_id,
        r.review_score,
        DATE_DIFF('day', CAST(s.order_estimated_delivery_date AS DATE), CAST(s.order_delivered_customer_date AS DATE)) AS days_late
    FROM order_summary s
    JOIN numbered_reviews r ON r.order_id = s.order_id AND r.rn = 1
    WHERE s.order_status = 'delivered'
      AND s.is_late IS NOT NULL
)
SELECT
    CASE
        WHEN days_late <= 0 THEN '1. on time'
        WHEN days_late <= 3 THEN '2. 1-3 days late'
        WHEN days_late <= 7 THEN '3. 4-7 days late'
        ELSE '4. 8+ days late'
    END AS lateness,
    COUNT(*) AS reviewed_orders,
    ROUND(AVG(review_score), 2) AS avg_rating
FROM deliveries
GROUP BY 1
ORDER BY 1;
