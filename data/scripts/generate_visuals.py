"""
generate_visuals.py
-------------------
Generates 10 publication-quality charts from the Superstore database
and saves them to data/visuals/.

Can be run standalone:
    python data/scripts/generate_visuals.py
Or imported:
    from data.scripts.generate_visuals import generate_charts
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import warnings
warnings.filterwarnings("ignore")

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
from sqlalchemy import create_engine

from config import cfg, get_logger
from data.scripts.data_connection import get_engine

logger = get_logger(__name__)

sns.set_theme(style="whitegrid", palette="Set2", font_scale=1.1)
COLORS = sns.color_palette("Set2")
MONTH_ORDER = ["Jan","Feb","Mar","Apr","May","Jun",
               "Jul","Aug","Sep","Oct","Nov","Dec"]


def _save(fig: plt.Figure, name: str) -> None:
    path = cfg.VISUALS_DIR / name
    fig.savefig(path, bbox_inches="tight", dpi=150)
    plt.close(fig)
    logger.info("  Saved: %s", name)


def generate_charts() -> None:
    """Generate all 10 charts and save to cfg.VISUALS_DIR."""
    engine = get_engine()
    cfg.VISUALS_DIR.mkdir(parents=True, exist_ok=True)

    logger.info("=" * 60)
    logger.info("GENERATING VISUALISATIONS  →  %s", cfg.VISUALS_DIR)
    logger.info("=" * 60)

    def q(sql: str) -> pd.DataFrame:
        return pd.read_sql(sql, con=engine)

    # ── 1. Sales vs Profit by Category ────────────────────────────────────────
    df1 = q("SELECT category, ROUND(SUM(sales),2) AS total_sales, "
            "ROUND(SUM(profit),2) AS total_profit FROM superstore_sales GROUP BY category")
    fig, ax = plt.subplots(figsize=(10, 5))
    melted = df1.melt(id_vars="category", value_vars=["total_sales","total_profit"],
                      var_name="Metric", value_name="Amount")
    sns.barplot(data=melted, x="category", y="Amount", hue="Metric", palette="Set2", ax=ax)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Sales vs Profit by Category", fontsize=14, fontweight="bold")
    ax.set_xlabel("Category"); ax.set_ylabel("Amount ($)")
    _save(fig, "01_category_sales_profit.png")

    # ── 2. Top 10 Sub-Categories by Sales ─────────────────────────────────────
    df2 = q("SELECT sub_category, ROUND(SUM(sales),2) AS total_sales "
            "FROM superstore_sales GROUP BY sub_category ORDER BY total_sales DESC LIMIT 10")
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=df2, x="total_sales", y="sub_category",
                palette="viridis", hue="sub_category", legend=False, ax=ax)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Top 10 Sub-Categories by Total Sales", fontsize=14, fontweight="bold")
    ax.set_xlabel("Total Sales ($)"); ax.set_ylabel("Sub-Category")
    _save(fig, "02_top_subcategories_sales.png")

    # ── 3. Monthly Revenue Trend ───────────────────────────────────────────────
    df3 = q("SELECT order_month_name, ROUND(SUM(sales),2) AS total_sales "
            "FROM superstore_sales GROUP BY order_month, order_month_name ORDER BY order_month")
    df3["order_month_name"] = pd.Categorical(df3["order_month_name"],
                                              categories=MONTH_ORDER, ordered=True)
    df3 = df3.sort_values("order_month_name")
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(df3["order_month_name"], df3["total_sales"],
            marker="o", linewidth=2.5, color=COLORS[0], markersize=7)
    ax.fill_between(df3["order_month_name"], df3["total_sales"], alpha=0.15, color=COLORS[0])
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Monthly Revenue Trend (All Years Combined)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Month"); ax.set_ylabel("Total Sales ($)")
    _save(fig, "03_monthly_revenue_trend.png")

    # ── 4. Regional Sales & Profit ─────────────────────────────────────────────
    df4 = q("SELECT region, ROUND(SUM(sales),2) AS total_sales, "
            "ROUND(SUM(profit),2) AS total_profit FROM superstore_sales "
            "GROUP BY region ORDER BY total_sales DESC")
    fig, ax = plt.subplots(figsize=(10, 5))
    melted4 = df4.melt(id_vars="region", value_vars=["total_sales","total_profit"],
                       var_name="Metric", value_name="Amount")
    sns.barplot(data=melted4, x="region", y="Amount", hue="Metric", palette="Set1", ax=ax)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Regional Sales & Profit Performance", fontsize=14, fontweight="bold")
    ax.set_xlabel("Region"); ax.set_ylabel("Amount ($)")
    _save(fig, "04_regional_performance.png")

    # ── 5. Customer Segment Revenue Share ─────────────────────────────────────
    df5 = q("SELECT segment, ROUND(SUM(sales),2) AS total_sales "
            "FROM superstore_sales GROUP BY segment ORDER BY total_sales DESC")
    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        df5["total_sales"], labels=df5["segment"], autopct="%1.1f%%",
        startangle=140, colors=sns.color_palette("Set2", len(df5)),
        wedgeprops={"edgecolor": "white", "linewidth": 2},
    )
    for at in autotexts:
        at.set_fontsize(12)
    ax.set_title("Revenue Share by Customer Segment", fontsize=14, fontweight="bold")
    _save(fig, "05_segment_revenue_share.png")

    # ── 6. Discount Band vs Average Profit ────────────────────────────────────
    df6 = q("""
        SELECT
            CASE
                WHEN discount = 0     THEN '0% – No discount'
                WHEN discount <= 0.10 THEN '1–10%'
                WHEN discount <= 0.20 THEN '11–20%'
                WHEN discount <= 0.30 THEN '21–30%'
                WHEN discount <= 0.50 THEN '31–50%'
                ELSE                       '> 50%'
            END AS discount_band,
            ROUND(AVG(profit), 2) AS avg_profit
        FROM superstore_sales
        GROUP BY discount_band
    """)
    band_order = ["0% – No discount","1–10%","11–20%","21–30%","31–50%","> 50%"]
    df6["discount_band"] = pd.Categorical(df6["discount_band"],
                                           categories=band_order, ordered=True)
    df6 = df6.sort_values("discount_band")
    colors6 = [COLORS[0] if v >= 0 else "#e74c3c" for v in df6["avg_profit"]]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(df6["discount_band"], df6["avg_profit"],
           color=colors6, edgecolor="white", linewidth=0.8)
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Average Profit per Order by Discount Band", fontsize=14, fontweight="bold")
    ax.set_xlabel("Discount Band"); ax.set_ylabel("Avg Profit ($)")
    _save(fig, "06_discount_impact_on_profit.png")

    # ── 7. Yearly Sales Growth ─────────────────────────────────────────────────
    df7 = q("SELECT order_year, ROUND(SUM(sales),2) AS total_sales "
            "FROM superstore_sales GROUP BY order_year ORDER BY order_year")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(df7["order_year"].astype(str), df7["total_sales"],
            marker="o", linewidth=2.5, markersize=10, color=COLORS[1])
    for _, row in df7.iterrows():
        ax.annotate(f"${row['total_sales']:,.0f}",
                    (str(int(row["order_year"])), row["total_sales"]),
                    textcoords="offset points", xytext=(0, 10),
                    ha="center", fontsize=10)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Yearly Sales Growth", fontsize=14, fontweight="bold")
    ax.set_xlabel("Year"); ax.set_ylabel("Total Sales ($)")
    _save(fig, "07_yearly_sales_growth.png")

    # ── 8. Shipping Mode – Average Days ───────────────────────────────────────
    df8 = q("SELECT ship_mode, ROUND(AVG(shipping_days), 1) AS avg_days, COUNT(*) AS orders "
            "FROM superstore_sales GROUP BY ship_mode ORDER BY avg_days")
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(df8["ship_mode"], df8["avg_days"],
                   color=sns.color_palette("Blues_d", len(df8)), edgecolor="white")
    for bar, val in zip(bars, df8["avg_days"]):
        ax.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height() / 2,
                f"{val} days", va="center", fontsize=11)
    ax.set_title("Average Shipping Days by Ship Mode", fontsize=14, fontweight="bold")
    ax.set_xlabel("Average Days"); ax.set_ylabel("Ship Mode")
    _save(fig, "08_shipping_mode_avg_days.png")

    # ── 9. Profit Margin by Sub-Category ──────────────────────────────────────
    df9 = q("""
        SELECT sub_category,
               ROUND(SUM(profit)/NULLIF(SUM(sales),0)*100, 2) AS margin_pct
        FROM superstore_sales
        GROUP BY sub_category
        ORDER BY margin_pct
    """)
    colors9 = ["#e74c3c" if v < 0 else COLORS[2] for v in df9["margin_pct"]]
    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(df9["sub_category"], df9["margin_pct"], color=colors9, edgecolor="white")
    ax.axvline(0, color="black", linewidth=0.9, linestyle="--")
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:.1f}%"))
    ax.set_title("Profit Margin (%) by Sub-Category", fontsize=14, fontweight="bold")
    ax.set_xlabel("Profit Margin (%)"); ax.set_ylabel("Sub-Category")
    _save(fig, "09_profit_margin_by_subcategory.png")

    # ── 10. Top 10 Most Profitable Products ───────────────────────────────────
    df10 = q("""
        SELECT product_name, ROUND(SUM(profit), 2) AS total_profit
        FROM superstore_sales
        GROUP BY product_name
        ORDER BY total_profit DESC
        LIMIT 10
    """)
    df10["short_name"] = df10["product_name"].str[:45]
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.barplot(data=df10, x="total_profit", y="short_name",
                palette="mako", hue="short_name", legend=False, ax=ax)
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Top 10 Most Profitable Products", fontsize=14, fontweight="bold")
    ax.set_xlabel("Total Profit ($)"); ax.set_ylabel("Product")
    _save(fig, "10_top10_profitable_products.png")

    logger.info("All 10 charts saved to: %s", cfg.VISUALS_DIR)


if __name__ == "__main__":
    try:
        generate_charts()
    except FileNotFoundError as exc:
        logger.error(exc)
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error during chart generation: %s", exc)
        sys.exit(1)
