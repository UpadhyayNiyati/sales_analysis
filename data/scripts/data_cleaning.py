"""
data_cleaning.py
----------------
Loads the raw Superstore CSV, performs cleaning and feature engineering,
and saves the result to data/processed/Cleaned_Superstore.csv.

Can be run standalone:
    python data/scripts/data_cleaning.py
Or imported and called:
    from data.scripts.data_cleaning import clean_data
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pandas as pd
import numpy as np

from config import cfg, get_logger

logger = get_logger(__name__)


def clean_data() -> pd.DataFrame:
    """
    Full cleaning pipeline.

    Returns
    -------
    pd.DataFrame
        Cleaned and feature-engineered DataFrame (also saved to disk).

    Raises
    ------
    FileNotFoundError
        If the raw CSV is not found at the configured path.
    """
    logger.info("=" * 60)
    logger.info("DATA CLEANING PIPELINE")
    logger.info("=" * 60)

    # ── 1. Load ────────────────────────────────────────────────────────────────
    if not cfg.RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Raw file not found at: {cfg.RAW_DATA_PATH}\n"
            "Place 'Sample - Superstore.csv' inside data/raw/."
        )

    df = pd.read_csv(cfg.RAW_DATA_PATH, encoding="latin1")
    logger.info("[1/6] Loaded raw data  →  %s rows × %s columns", f"{df.shape[0]:,}", df.shape[1])

    # ── 2. Normalise column names ──────────────────────────────────────────────
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(r"[\s\-]+", "_", regex=True)
    )
    logger.info("[2/6] Columns normalised: %s", df.columns.tolist())

    # ── 3. Drop duplicates ─────────────────────────────────────────────────────
    before = len(df)
    df.drop_duplicates(inplace=True)
    dropped = before - len(df)
    logger.info("[3/6] Duplicates removed: %d rows dropped", dropped)

    # ── 4. Fix dtypes ──────────────────────────────────────────────────────────
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["ship_date"]  = pd.to_datetime(df["ship_date"],  errors="coerce")

    if "postal_code" in df.columns:
        df["postal_code"] = df["postal_code"].fillna(0).astype(int)

    for col in ["sales", "profit", "discount"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
        else:
            logger.warning("Expected column '%s' not found in raw data.", col)

    df["quantity"] = pd.to_numeric(df.get("quantity", 0), errors="coerce").fillna(0).astype(int)
    logger.info("[4/6] Data types corrected")

    # ── 5. Feature engineering ─────────────────────────────────────────────────
    df["shipping_days"]    = (df["ship_date"] - df["order_date"]).dt.days
    df["profit_margin"]    = np.where(df["sales"] != 0, df["profit"] / df["sales"], 0).round(4)
    df["is_profitable"]    = (df["profit"] > 0).astype(int)
    df["revenue_per_unit"] = np.where(df["quantity"] != 0, df["sales"] / df["quantity"], 0).round(2)
    df["order_year"]       = df["order_date"].dt.year
    df["order_month"]      = df["order_date"].dt.month
    df["order_quarter"]    = df["order_date"].dt.quarter
    df["order_month_name"] = df["order_date"].dt.strftime("%b")
    df["high_discount"]    = (df["discount"] > 0.20).astype(int)
    logger.info("[5/6] Feature engineering done  →  %d columns total", df.shape[1])

    # ── 6. Save ────────────────────────────────────────────────────────────────
    cfg.PROCESSED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cfg.PROCESSED_DATA_PATH, index=False)
    logger.info("[6/6] Saved cleaned data  →  %s", cfg.PROCESSED_DATA_PATH)
    logger.info("Cleaning complete  |  Final shape: %s rows × %d columns",
                f"{df.shape[0]:,}", df.shape[1])

    return df


if __name__ == "__main__":
    try:
        clean_data()
    except FileNotFoundError as exc:
        logger.error(exc)
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error during data cleaning: %s", exc)
        sys.exit(1)
