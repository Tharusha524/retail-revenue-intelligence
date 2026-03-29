-- ══════════════════════════════════════════════════════════
-- 02_executive_kpis.sql — Core Business KPIs
-- CTE-based queries for executive dashboard
-- ══════════════════════════════════════════════════════════

-- ── Overall KPIs ─────────────────────────────────────────
SELECT
    COUNT(DISTINCT order_id)                         AS total_orders,
    COUNT(DISTINCT customer_id)                      AS total_customers,
    COUNT(DISTINCT product_id)                       AS total_products,
    ROUND(SUM(sales), 2)                             AS total_revenue,
    ROUND(SUM(profit), 2)                            AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2)  AS overall_margin_pct,
    ROUND(AVG(sales), 2)                             AS avg_order_value,
    ROUND(AVG(discount) * 100, 2)                    AS avg_discount_pct,
    ROUND(AVG(CASE WHEN returned = 1 THEN 1.0 ELSE 0.0 END) * 100, 2) AS return_rate_pct
FROM sales.orders;


-- ── Year-over-Year Performance ────────────────────────────
WITH yearly AS (
    SELECT
        year,
        ROUND(SUM(sales), 2)                         AS revenue,
        ROUND(SUM(profit), 2)                        AS profit,
        COUNT(DISTINCT order_id)                     AS orders,
        COUNT(DISTINCT customer_id)                  AS customers,
        ROUND(AVG(discount) * 100, 2)               AS avg_discount_pct
    FROM sales.orders
    GROUP BY year
)
SELECT
    y.*,
    ROUND((y.revenue - LAG(y.revenue) OVER (ORDER BY y.year))
          / NULLIF(LAG(y.revenue) OVER (ORDER BY y.year), 0) * 100, 1)
        AS yoy_revenue_growth_pct,
    ROUND((y.profit - LAG(y.profit) OVER (ORDER BY y.year))
          / NULLIF(LAG(y.profit) OVER (ORDER BY y.year), 0) * 100, 1)
        AS yoy_profit_growth_pct,
    ROUND(y.profit / NULLIF(y.revenue, 0) * 100, 2) AS margin_pct
FROM yearly y
ORDER BY y.year;


-- ── Revenue & Profit by Category ──────────────────────────
SELECT
    category,
    ROUND(SUM(sales), 2)                             AS revenue,
    ROUND(SUM(profit), 2)                            AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2) AS margin_pct,
    COUNT(DISTINCT order_id)                         AS orders,
    ROUND(AVG(discount) * 100, 2)                    AS avg_discount_pct,
    ROUND(AVG(CASE WHEN returned = 1 THEN 1.0 ELSE 0.0 END) * 100, 2) AS return_rate_pct
FROM sales.orders
GROUP BY category
ORDER BY revenue DESC;


-- ── Revenue & Profit by Region ────────────────────────────
SELECT
    region,
    ROUND(SUM(sales), 2)                             AS revenue,
    ROUND(SUM(profit), 2)                            AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2) AS margin_pct,
    COUNT(DISTINCT customer_id)                       AS customers
FROM sales.orders
GROUP BY region
ORDER BY revenue DESC;


-- ── Top 10 Most Profitable Customers ──────────────────────
SELECT
    customer_id,
    customer_name,
    segment,
    region,
    COUNT(DISTINCT order_id)    AS orders,
    ROUND(SUM(sales), 2)       AS total_revenue,
    ROUND(SUM(profit), 2)      AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2) AS margin_pct
FROM sales.orders
GROUP BY customer_id, customer_name, segment, region
ORDER BY total_profit DESC
LIMIT 10;


-- ── Bottom 10 Customers (Profit-Negative) ─────────────────
SELECT
    customer_id,
    customer_name,
    segment,
    region,
    COUNT(DISTINCT order_id)    AS orders,
    ROUND(SUM(sales), 2)       AS total_revenue,
    ROUND(SUM(profit), 2)      AS total_profit,
    ROUND(AVG(discount) * 100, 2) AS avg_discount_pct
FROM sales.orders
GROUP BY customer_id, customer_name, segment, region
ORDER BY total_profit ASC
LIMIT 10;
