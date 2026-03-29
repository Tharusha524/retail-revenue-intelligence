-- ══════════════════════════════════════════════════════════
-- ADVANCED CUSTOMER SEGMENTATION
-- Percentile ranking + multi-metric scoring
-- ══════════════════════════════════════════════════════════

WITH customer_metrics AS (
    SELECT
        customer_id,
        customer_name,
        segment,
        region,
        COUNT(DISTINCT order_id)                     AS frequency,
        ROUND(SUM(sales), 2)                         AS monetary,
        ROUND(AVG(sales), 2)                         AS avg_order_value,
        ROUND(SUM(profit), 2)                        AS total_profit,
        ROUND(AVG(profit_margin) * 100, 2)           AS avg_margin_pct,
        MAX(order_date)                              AS last_order_date,
        MIN(order_date)                              AS first_order_date,
        CURRENT_DATE - MAX(order_date)               AS recency_days,
        COUNT(DISTINCT category)                     AS category_breadth,
        ROUND(AVG(discount) * 100, 1)               AS avg_discount_pct,
        SUM(returned)                                AS return_count
    FROM sales.orders
    GROUP BY customer_id, customer_name, segment, region
),

rfm_scores AS (
    SELECT *,
        -- Recency score: lower days = better = higher score
        NTILE(5) OVER (ORDER BY recency_days DESC)  AS r_score,
        -- Frequency score: more orders = higher score
        NTILE(5) OVER (ORDER BY frequency)          AS f_score,
        -- Monetary score: more revenue = higher score
        NTILE(5) OVER (ORDER BY monetary)           AS m_score,
        -- Profitability percentile
        PERCENT_RANK() OVER (ORDER BY total_profit) AS profit_percentile
    FROM customer_metrics
),

classified AS (
    SELECT *,
        (r_score + f_score + m_score)               AS rfm_total,
        CASE
            WHEN (r_score + f_score + m_score) >= 13 THEN 'Champions'
            WHEN (r_score + f_score + m_score) >= 10 THEN 'Loyal'
            WHEN r_score >= 4 AND (f_score + m_score) < 6 THEN 'Promising'
            WHEN r_score <= 2 AND (f_score + m_score) >= 8 THEN 'At Risk'
            WHEN (r_score + f_score + m_score) <= 5  THEN 'Lost'
            ELSE 'Needs Attention'
        END AS rfm_segment,
        -- Customer profitability tier
        CASE
            WHEN profit_percentile >= 0.80 THEN 'Top 20% (High Value)'
            WHEN profit_percentile >= 0.50 THEN 'Mid Tier'
            WHEN profit_percentile >= 0.20 THEN 'Low Tier'
            ELSE 'Bottom 20% (Value-Negative)'
        END AS profit_tier
    FROM rfm_scores
)

SELECT
    rfm_segment,
    profit_tier,
    COUNT(*)                        AS customer_count,
    ROUND(AVG(monetary), 2)         AS avg_lifetime_value,
    ROUND(AVG(recency_days), 0)     AS avg_days_inactive,
    ROUND(AVG(frequency), 1)        AS avg_orders,
    ROUND(AVG(avg_margin_pct), 2)   AS avg_margin_pct,
    ROUND(SUM(monetary), 2)         AS segment_total_revenue
FROM classified
GROUP BY rfm_segment, profit_tier
ORDER BY avg_lifetime_value DESC;
