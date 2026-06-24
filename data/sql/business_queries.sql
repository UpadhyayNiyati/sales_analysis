-- ============================================================
-- business_queries.sql  –  Superstore Sales Analysis
-- Run against superstore.db (SQLite)
-- ============================================================


-- ── 1. High-Level Business KPIs ─────────────────────────────
SELECT
    COUNT(DISTINCT order_id)                                     AS total_orders,
    COUNT(DISTINCT customer_id)                                  AS unique_customers,
    ROUND(SUM(sales),  2)                                        AS total_revenue,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    ROUND(AVG(sales),  2)                                        AS avg_order_value,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2)         AS profit_margin_pct
FROM superstore_sales;


-- ── 2. Sales & Profit by Category ───────────────────────────
SELECT
    category,
    ROUND(SUM(sales),  2)                                        AS total_sales,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2)         AS margin_pct
FROM superstore_sales
GROUP BY category
ORDER BY total_sales DESC;


-- ── 3. Top 10 Sub-Categories by Profit ──────────────────────
SELECT
    sub_category,
    category,
    ROUND(SUM(sales),  2)                                        AS total_sales,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2)         AS margin_pct
FROM superstore_sales
GROUP BY sub_category, category
ORDER BY total_profit DESC
LIMIT 10;


-- ── 4. Regional Performance ─────────────────────────────────
SELECT
    region,
    ROUND(SUM(sales),  2)                                        AS total_sales,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    COUNT(DISTINCT customer_id)                                  AS unique_customers
FROM superstore_sales
GROUP BY region
ORDER BY total_sales DESC;


-- ── 5. Top 5 Most Profitable Cities ─────────────────────────
SELECT
    city,
    state,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    ROUND(SUM(sales),  2)                                        AS total_sales
FROM superstore_sales
GROUP BY city, state
ORDER BY total_profit DESC
LIMIT 5;


-- ── 6. Customer Segment Analysis ────────────────────────────
SELECT
    segment,
    COUNT(DISTINCT customer_id)                                  AS unique_customers,
    ROUND(SUM(sales),  2)                                        AS total_revenue,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    ROUND(SUM(profit) / NULLIF(SUM(sales), 0) * 100, 2)         AS margin_pct,
    ROUND(SUM(sales) / NULLIF(COUNT(DISTINCT order_id), 0), 2)  AS avg_order_value
FROM superstore_sales
GROUP BY segment
ORDER BY total_revenue DESC;


-- ── 7. Monthly Sales Seasonality ────────────────────────────
SELECT
    order_month,
    order_month_name,
    ROUND(SUM(sales),  2)                                        AS total_sales,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    COUNT(DISTINCT order_id)                                     AS order_count
FROM superstore_sales
GROUP BY order_month, order_month_name
ORDER BY order_month;


-- ── 8. Yearly Revenue Growth ─────────────────────────────────
SELECT
    order_year,
    ROUND(SUM(sales),  2)                                        AS total_sales,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    COUNT(DISTINCT order_id)                                     AS orders
FROM superstore_sales
GROUP BY order_year
ORDER BY order_year;


-- ── 9. Discount Impact on Profitability ─────────────────────
SELECT
    CASE
        WHEN discount = 0          THEN '0%  – No discount'
        WHEN discount <= 0.10      THEN '1–10%'
        WHEN discount <= 0.20      THEN '11–20%'
        WHEN discount <= 0.30      THEN '21–30%'
        WHEN discount <= 0.50      THEN '31–50%'
        ELSE                            '> 50%'
    END                                                          AS discount_band,
    COUNT(*)                                                     AS orders,
    ROUND(SUM(sales),  2)                                        AS total_sales,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    ROUND(AVG(profit), 2)                                        AS avg_profit
FROM superstore_sales
GROUP BY discount_band
ORDER BY total_profit DESC;


-- ── 10. Shipping Mode Efficiency ────────────────────────────
SELECT
    ship_mode,
    COUNT(*)                                                     AS total_orders,
    ROUND(AVG(shipping_days), 1)                                 AS avg_shipping_days,
    ROUND(SUM(sales),  2)                                        AS total_sales,
    ROUND(SUM(profit), 2)                                        AS total_profit
FROM superstore_sales
GROUP BY ship_mode
ORDER BY avg_shipping_days;


-- ── 11. Loss-Making Sub-Categories ──────────────────────────
SELECT
    sub_category,
    category,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    ROUND(SUM(sales),  2)                                        AS total_sales,
    ROUND(AVG(discount) * 100, 1)                                AS avg_discount_pct
FROM superstore_sales
GROUP BY sub_category, category
HAVING total_profit < 0
ORDER BY total_profit ASC;


-- ── 12. Top 10 Most Profitable Products ─────────────────────
SELECT
    product_name,
    category,
    sub_category,
    ROUND(SUM(profit), 2)                                        AS total_profit,
    ROUND(SUM(sales),  2)                                        AS total_sales
FROM superstore_sales
GROUP BY product_name, category, sub_category
ORDER BY total_profit DESC
LIMIT 10;
