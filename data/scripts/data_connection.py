"""
data_connection.py
------------------
Loads the cleaned Superstore CSV into a local SQLite database and
runs a quick validation query.

Can be run standalone:
    python data/scripts/data_connection.py
Or imported:
    from data.scripts.data_connection import load_data_to_db, get_engine
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from config import cfg, get_logger

logger = get_logger(__name__)

TABLE_NAME = "superstore_sales"


def get_engine() -> Engine:
    """Return a SQLAlchemy engine for the project SQLite database."""
    if not cfg.DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at: {cfg.DB_PATH}\n"
            "Run data_cleaning.py then data_connection.py first."
        )
    return create_engine(f"sqlite:///{cfg.DB_PATH}")


def load_data_to_db() -> None:
    """
    Read the cleaned CSV and write it to the SQLite database.

    Raises
    ------
    FileNotFoundError
        If the cleaned CSV is missing.
    RuntimeError
        If row count after load does not match the source.
    """
    logger.info("=" * 60)
    logger.info("DATABASE LOAD PIPELINE")
    logger.info("=" * 60)

    # ── 1. Verify cleaned CSV exists ──────────────────────────────────────────
    if not cfg.PROCESSED_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Cleaned data not found at: {cfg.PROCESSED_DATA_PATH}\n"
            "Run data_cleaning.py first."
        )

    df = pd.read_csv(cfg.PROCESSED_DATA_PATH, parse_dates=["order_date", "ship_date"])
    logger.info("[1/3] Cleaned CSV loaded  →  %s rows × %d columns",
                f"{df.shape[0]:,}", df.shape[1])

    # ── 2. Push to SQLite ──────────────────────────────────────────────────────
    engine = create_engine(f"sqlite:///{cfg.DB_PATH}")
    df.to_sql(TABLE_NAME, con=engine, if_exists="replace", index=False)
    logger.info("[2/3] Data written to SQLite table '%s'  →  %s", TABLE_NAME, cfg.DB_PATH)

    # ── 3. Validate row count ─────────────────────────────────────────────────
    with engine.connect() as conn:
        row_count = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE_NAME}")).scalar()
        cols      = conn.execute(text(f"PRAGMA table_info({TABLE_NAME})")).fetchall()

    if row_count != len(df):
        raise RuntimeError(
            f"Row count mismatch: expected {len(df):,}, got {row_count:,} in DB."
        )

    logger.info("[3/3] Validation  →  %s rows confirmed in DB", f"{row_count:,}")
    logger.info("Columns in DB table: %s", [c[1] for c in cols])
    logger.info("Database load complete")


if __name__ == "__main__":
    try:
        load_data_to_db()
    except (FileNotFoundError, RuntimeError) as exc:
        logger.error(exc)
        sys.exit(1)
    except Exception as exc:
        logger.exception("Unexpected error during DB load: %s", exc)
        sys.exit(1)
