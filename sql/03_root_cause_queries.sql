-- ══════════════════════════════════════════════════════════
-- 03_root_cause_queries.sql — Diagnostic SQL Analytics
-- WHY did profit decline despite revenue growth?
-- ══════════════════════════════════════════════════════════

-- ── Discount Band Profitability Analysis ──────────────────
WITH discount_bands AS (
    SELECT
        CASE
            WHEN discount = 0    THEN 'No Discount'
            WHEN discount <= 0.1 THEN '1-10%'
            WHEN discount <= 0.2 THEN '11-20%'
            WHEN discount <= 0.3 THEN '21-30%'
            ELSE '31%+'
        END AS discount_band,
        sales,
        profit,
        profit_margin,
        is_profitable
    FROM sales.orders
)
SELECT
    discount_band,
    COUNT(*)                                          AS orders,
    ROUND(AVG(profit_margin) * 100, 2)               AS avg_margin_pct,
    ROUND((1 - AVG(CASE WHEN is_profitable THEN 1.0 ELSE 0.0 END)) * 100, 1) AS loss_rate_pct,
    ROUND(SUM(profit), 2)                            AS total_profit,
    ROUND(SUM(sales), 2)                             AS total_revenue,
    ROUND(SUM(profit) / COUNT(*), 2)                 AS profit_per_order
FROM discount_bands
GROUP BY discount_band
ORDER BY
    CASE discount_band
        WHEN 'No Discount' THEN 1
        WHEN '1-10%' THEN 2
        WHEN '11-20%' THEN 3
        WHEN '21-30%' THEN 4
        WHEN '31%+' THEN 5
    END;


-- ── Discount Escalation by Year ──────────────────────────
SELECT
    year,
    ROUND(AVG(discount) * 100, 2)                    AS avg_discount_pct,
    ROUND(SUM(CASE WHEN discount > 0.2 THEN 1 ELSE 0 END)::NUMERIC
          / COUNT(*) * 100, 1)                       AS pct_orders_over_20_disc,
    ROUND(SUM(sales), 2)                             AS revenue,
    ROUND(SUM(profit), 2)                            AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2) AS margin_pct
FROM sales.orders
GROUP BY year
ORDER BY year;


-- ── Sub-Category Profitability (Loss Makers) ─────────────
SELECT
    category,
    sub_category,
    ROUND(SUM(sales), 2)                             AS revenue,
    ROUND(SUM(profit), 2)                            AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2) AS margin_pct,
    COUNT(*)                                         AS orders,
    ROUND(AVG(discount) * 100, 2)                    AS avg_discount_pct,
    ROUND(AVG(CASE WHEN returned = 1 THEN 1.0 ELSE 0.0 END) * 100, 1) AS return_rate_pct,
    CASE WHEN SUM(profit) < 0 THEN 'LOSS MAKER' ELSE 'Profitable' END AS status
FROM sales.orders
GROUP BY category, sub_category
ORDER BY profit ASC;


-- ── Profit Destroyed by Over-Discounting ─────────────────
WITH metrics AS (
    SELECT
        -- Average margin when discount is reasonable (<=20%)
        (SELECT AVG(profit_margin) FROM sales.orders WHERE discount <= 0.2) AS viable_margin,
        -- Total revenue and actual profit from over-discounted orders
        SUM(CASE WHEN discount > 0.2 THEN sales ELSE 0 END)               AS overdiscounted_revenue,
        SUM(CASE WHEN discount > 0.2 THEN profit ELSE 0 END)              AS overdiscounted_actual_profit
    FROM sales.orders
)
SELECT
    ROUND(overdiscounted_revenue, 2)                                      AS revenue_over_20_disc,
    ROUND(overdiscounted_actual_profit, 2)                                AS actual_profit,
    ROUND(overdiscounted_revenue * viable_margin, 2)                      AS potential_profit,
    ROUND(overdiscounted_revenue * viable_margin - overdiscounted_actual_profit, 2) AS profit_destroyed
FROM metrics;


-- ── Return Impact by Category ─────────────────────────────
SELECT
    category,
    COUNT(*)                                         AS total_orders,
    SUM(returned)                                    AS returned_orders,
    ROUND(AVG(CASE WHEN returned = 1 THEN 1.0 ELSE 0.0 END) * 100, 2) AS return_rate_pct,
    ROUND(SUM(CASE WHEN returned = 1 THEN sales ELSE 0 END), 2)        AS returned_revenue,
    ROUND(SUM(CASE WHEN returned = 1 THEN profit ELSE 0 END), 2)       AS returned_profit
FROM sales.orders
GROUP BY category
ORDER BY return_rate_pct DESC;
