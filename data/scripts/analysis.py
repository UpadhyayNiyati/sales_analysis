"""
analysis.py
-----------
Runs the full analytical suite against the Superstore SQLite database
and logs structured insights.

Can be run standalone:
    python data/scripts/analysis.py
Or imported:
    from data.scripts.analysis import run_analysis
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pandas as pd
import numpy as np

from config import cfg, get_logger
from data.scripts.data_connection import get_engine

logger = get_logger(__name__)


def run_analysis() -> None:
    """Run all 10 analytical sections and log results."""

    engine = get_engine()

    def q(sql: str) -> pd.DataFrame:
        return pd.read_sql(sql, con=engine)

    def section(title: str) -> None:
        logger.info("")
        logger.info("=" * 60)
        logger.info("  %s", title)
        logger.info("=" * 60)

    # ── 1. Business KPI Overview ───────────────────────────────────────────────
    section("1. BUSINESS KPI OVERVIEW")
    kpi = q("""
        SELECT
            COUNT(DISTINCT order_id)                             AS total_orders,
            COUNT(DISTINCT customer_id)                          AS unique_customers,
            COUNT(*)                                             AS total_line_items,
            ROUND(SUM(sales),  2)                                AS total_revenue,
            ROUND(SUM(profit), 2)                                AS total_profit,
            ROUND(AVG(sales),  2)                                AS avg_order_value,
            ROUND(SUM(profit) / NULLIF(SUM(sales),0) * 100, 2)  AS profit_margin_pct
        FROM superstore_sales
    """)
    for key, val in kpi.iloc[0].items():
        logger.info("  %-25s %s", key, val)

    # ── 2. Category & Sub-Category Performance ─────────────────────────────────
    section("2. SALES & PROFIT BY CATEGORY")
    cat = q("""
        SELECT category,
               ROUND(SUM(sales),  2)                               AS total_sales,
               ROUND(SUM(profit), 2)                               AS total_profit,
               ROUND(SUM(profit)/NULLIF(SUM(sales),0)*100, 2)      AS margin_pct,
               COUNT(DISTINCT order_id)                            AS orders
        FROM superstore_sales
        GROUP BY category
        ORDER BY total_sales DESC
    """)
    logger.info("\n%s", cat.to_string(index=False))

    section("2b. TOP 10 SUB-CATEGORIES BY PROFIT")
    subcat = q("""
        SELECT sub_category, category,
               ROUND(SUM(sales),  2)                              AS total_sales,
               ROUND(SUM(profit), 2)                              AS total_profit,
               ROUND(SUM(profit)/NULLIF(SUM(sales),0)*100, 2)     AS margin_pct
        FROM superstore_sales
        GROUP BY sub_category, category
        ORDER BY total_profit DESC
        LIMIT 10
    """)
    logger.info("\n%s", subcat.to_string(index=False))

    # ── 3. Regional Performance ────────────────────────────────────────────────
    section("3. REGIONAL PERFORMANCE")
    region = q("""
        SELECT region,
               ROUND(SUM(sales),  2)                              AS total_sales,
               ROUND(SUM(profit), 2)                              AS total_profit,
               ROUND(SUM(profit)/NULLIF(SUM(sales),0)*100, 2)     AS margin_pct,
               COUNT(DISTINCT customer_id)                        AS customers
        FROM superstore_sales
        GROUP BY region
        ORDER BY total_sales DESC
    """)
    logger.info("\n%s", region.to_string(index=False))

    section("3b. TOP 10 CITIES BY PROFIT")
    cities = q("""
        SELECT city, state, region,
               ROUND(SUM(profit), 2) AS total_profit,
               ROUND(SUM(sales),  2) AS total_sales
        FROM superstore_sales
        GROUP BY city, state, region
        ORDER BY total_profit DESC
        LIMIT 10
    """)
    logger.info("\n%s", cities.to_string(index=False))

    # ── 4. Customer Segment Analysis ──────────────────────────────────────────
    section("4. CUSTOMER SEGMENT ANALYSIS")
    seg = q("""
        SELECT segment,
               COUNT(DISTINCT customer_id)                           AS unique_customers,
               COUNT(DISTINCT order_id)                              AS total_orders,
               ROUND(SUM(sales),  2)                                 AS total_revenue,
               ROUND(SUM(profit), 2)                                 AS total_profit,
               ROUND(SUM(profit)/NULLIF(SUM(sales),0)*100, 2)        AS margin_pct,
               ROUND(SUM(sales)/NULLIF(COUNT(DISTINCT order_id),0),2) AS avg_order_value
        FROM superstore_sales
        GROUP BY segment
        ORDER BY total_revenue DESC
    """)
    logger.info("\n%s", seg.to_string(index=False))

    # ── 5. Yearly & Monthly Trends ────────────────────────────────────────────
    section("5a. YEARLY SALES TREND")
    yearly = q("""
        SELECT order_year,
               ROUND(SUM(sales),  2) AS total_sales,
               ROUND(SUM(profit), 2) AS total_profit,
               COUNT(DISTINCT order_id) AS orders
        FROM superstore_sales
        GROUP BY order_year
        ORDER BY order_year
    """)
    logger.info("\n%s", yearly.to_string(index=False))

    section("5b. MONTHLY REVENUE (ALL YEARS COMBINED)")
    monthly = q("""
        SELECT order_month, order_month_name,
               ROUND(SUM(sales),  2) AS total_sales,
               ROUND(SUM(profit), 2) AS total_profit
        FROM superstore_sales
        GROUP BY order_month, order_month_name
        ORDER BY order_month
    """)
    logger.info("\n%s", monthly.to_string(index=False))

    # ── 6. Shipping Efficiency ────────────────────────────────────────────────
    section("6. SHIPPING MODE PERFORMANCE")
    ship = q("""
        SELECT ship_mode,
               COUNT(*)                     AS total_orders,
               ROUND(AVG(shipping_days), 1) AS avg_shipping_days,
               ROUND(SUM(sales),  2)        AS total_sales,
               ROUND(SUM(profit), 2)        AS total_profit
        FROM superstore_sales
        GROUP BY ship_mode
        ORDER BY avg_shipping_days
    """)
    logger.info("\n%s", ship.to_string(index=False))

    # ── 7. Discount Impact ────────────────────────────────────────────────────
    section("7. DISCOUNT IMPACT ON PROFITABILITY")
    disc = q("""
        SELECT
            CASE
                WHEN discount = 0     THEN '0%  – No discount'
                WHEN discount <= 0.10 THEN '1–10%'
                WHEN discount <= 0.20 THEN '11–20%'
                WHEN discount <= 0.30 THEN '21–30%'
                WHEN discount <= 0.50 THEN '31–50%'
                ELSE                       '> 50%'
            END AS discount_band,
            COUNT(*)                  AS orders,
            ROUND(SUM(sales),  2)     AS total_sales,
            ROUND(SUM(profit), 2)     AS total_profit,
            ROUND(AVG(profit), 2)     AS avg_profit_per_order
        FROM superstore_sales
        GROUP BY discount_band
        ORDER BY total_profit DESC
    """)
    logger.info("\n%s", disc.to_string(index=False))

    # ── 8. Top 10 Products ────────────────────────────────────────────────────
    section("8a. TOP 10 PRODUCTS BY SALES")
    logger.info("\n%s", q("""
        SELECT product_name, category, sub_category,
               ROUND(SUM(sales),  2) AS total_sales,
               ROUND(SUM(profit), 2) AS total_profit
        FROM superstore_sales
        GROUP BY product_name, category, sub_category
        ORDER BY total_sales DESC LIMIT 10
    """).to_string(index=False))

    section("8b. TOP 10 PRODUCTS BY PROFIT")
    logger.info("\n%s", q("""
        SELECT product_name, category, sub_category,
               ROUND(SUM(profit), 2) AS total_profit,
               ROUND(SUM(sales),  2) AS total_sales
        FROM superstore_sales
        GROUP BY product_name, category, sub_category
        ORDER BY total_profit DESC LIMIT 10
    """).to_string(index=False))

    # ── 9. Loss-Making Sub-Categories ────────────────────────────────────────
    section("9. LOSS-MAKING SUB-CATEGORIES")
    loss = q("""
        SELECT sub_category, category,
               ROUND(SUM(profit), 2)         AS total_profit,
               ROUND(SUM(sales),  2)         AS total_sales,
               ROUND(AVG(discount)*100, 1)   AS avg_discount_pct
        FROM superstore_sales
        GROUP BY sub_category, category
        HAVING total_profit < 0
        ORDER BY total_profit ASC
    """)
    if loss.empty:
        logger.info("  No loss-making sub-categories found.")
    else:
        logger.info("\n%s", loss.to_string(index=False))

    # ── 10. YoY Growth ────────────────────────────────────────────────────────
    section("10. YEAR-OVER-YEAR REVENUE GROWTH")
    yoy = q("""
        SELECT order_year, ROUND(SUM(sales), 2) AS revenue
        FROM superstore_sales
        GROUP BY order_year
        ORDER BY order_year
    """)
    yoy["prev_revenue"]  = yoy["revenue"].shift(1)
    yoy["yoy_growth_pct"] = (
        (yoy["revenue"] - yoy["prev_revenue"]) / yoy["prev_revenue"] * 100
    ).round(2)
    logger.info("\n%s", yoy[["order_year","revenue","yoy_growth_pct"]].to_string(index=False))

    logger.info("")
    logger.info("Analysis complete")


if __name__ == "__main__":
    try:
        run_analysis()
    except FileNotFoundError as exc:
        logger.error(exc)
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error during analysis: %s", exc)
        sys.exit(1)
