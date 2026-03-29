-- ══════════════════════════════════════════════════════════
-- PROFESSIONAL COHORT RETENTION QUERY
-- Multi-CTE structure — industry standard pattern
-- ══════════════════════════════════════════════════════════

WITH first_purchases AS (
    -- Get each customer's first ever purchase month
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM sales.orders
    GROUP BY customer_id
),

customer_activity AS (
    -- Join each order to its customer's cohort
    SELECT
        o.customer_id,
        fp.cohort_month,
        DATE_TRUNC('month', o.order_date) AS order_month,
        o.sales,
        o.profit
    FROM sales.orders o
    JOIN first_purchases fp USING (customer_id)
),

cohort_index AS (
    -- Calculate how many months after first purchase each order was
    SELECT
        *,
        EXTRACT(YEAR  FROM AGE(order_month, cohort_month)) * 12 +
        EXTRACT(MONTH FROM AGE(order_month, cohort_month)) AS months_since_first
    FROM customer_activity
),

cohort_sizes AS (
    -- How many customers in each cohort (month 0)
    SELECT
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_size
    FROM cohort_index
    WHERE months_since_first = 0
    GROUP BY cohort_month
),

retention_counts AS (
    -- Count active customers per cohort per month
    SELECT
        ci.cohort_month,
        ci.months_since_first,
        COUNT(DISTINCT ci.customer_id) AS active_customers,
        ROUND(SUM(ci.sales), 2)        AS cohort_revenue
    FROM cohort_index ci
    GROUP BY ci.cohort_month, ci.months_since_first
)

-- Final retention matrix with % calculation
SELECT
    rc.cohort_month,
    rc.months_since_first,
    cs.cohort_size,
    rc.active_customers,
    ROUND(rc.active_customers::NUMERIC / cs.cohort_size * 100, 1) AS retention_pct,
    rc.cohort_revenue,
    ROUND(rc.cohort_revenue / rc.active_customers, 2)             AS revenue_per_active_customer
FROM retention_counts rc
JOIN cohort_sizes cs USING (cohort_month)
ORDER BY rc.cohort_month, rc.months_since_first;
