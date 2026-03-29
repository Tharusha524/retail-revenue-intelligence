-- ══════════════════════════════════════════════════════════
-- ROLLING METRICS — Month-over-Month & Moving Averages
-- ══════════════════════════════════════════════════════════

WITH monthly_summary AS (
    SELECT
        DATE_TRUNC('month', order_date)          AS month,
        ROUND(SUM(sales), 2)                     AS revenue,
        ROUND(SUM(profit), 2)                    AS profit,
        COUNT(DISTINCT order_id)                 AS orders,
        COUNT(DISTINCT customer_id)              AS unique_customers,
        ROUND(AVG(profit_margin) * 100, 2)       AS avg_margin_pct,
        ROUND(AVG(discount) * 100, 2)            AS avg_discount_pct
    FROM sales.orders
    GROUP BY DATE_TRUNC('month', order_date)
),

with_rolling AS (
    SELECT
        month,
        revenue,
        profit,
        orders,
        unique_customers,
        avg_margin_pct,
        avg_discount_pct,

        -- Month-over-month growth
        ROUND(
            (revenue - LAG(revenue) OVER (ORDER BY month))
            / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) * 100, 1
        ) AS mom_revenue_growth_pct,

        -- 3-month rolling average revenue
        ROUND(AVG(revenue) OVER (
            ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2) AS revenue_3m_avg,

        -- 3-month rolling profit margin
        ROUND(AVG(avg_margin_pct) OVER (
            ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2) AS margin_3m_avg,

        -- Year-over-year comparison
        ROUND(
            (revenue - LAG(revenue, 12) OVER (ORDER BY month))
            / NULLIF(LAG(revenue, 12) OVER (ORDER BY month), 0) * 100, 1
        ) AS yoy_growth_pct,

        -- Cumulative revenue for the year
        ROUND(SUM(revenue) OVER (
            PARTITION BY EXTRACT(YEAR FROM month)
            ORDER BY month
        ), 2) AS ytd_revenue,

        -- Revenue rank within each year (best month)
        RANK() OVER (
            PARTITION BY EXTRACT(YEAR FROM month)
            ORDER BY revenue DESC
        ) AS revenue_rank_in_year

    FROM monthly_summary
)

SELECT * FROM with_rolling
ORDER BY month;
