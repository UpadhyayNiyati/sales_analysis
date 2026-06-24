"""
tests/test_database.py
----------------------
Integration tests for the database load pipeline.
Run:  python -m pytest tests/ -v
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
import pytest
from sqlalchemy import text

from config import cfg
from data.scripts.data_connection import get_engine, load_data_to_db, TABLE_NAME


# ── helpers ────────────────────────────────────────────────────────────────────
def _ensure_db():
    if not cfg.DB_PATH.exists():
        load_data_to_db()


# ── tests ──────────────────────────────────────────────────────────────────────
class TestDatabase:

    @pytest.fixture(scope="class", autouse=True)
    def engine(self, request):
        _ensure_db()
        request.cls.engine = get_engine()

    def test_db_file_exists(self):
        assert cfg.DB_PATH.exists(), f"Database not found at {cfg.DB_PATH}"

    def test_table_exists(self):
        with self.engine.connect() as conn:
            tables = conn.execute(
                text("SELECT name FROM sqlite_master WHERE type='table'")
            ).fetchall()
        names = [t[0] for t in tables]
        assert TABLE_NAME in names, f"Table '{TABLE_NAME}' not found in DB"

    def test_row_count_positive(self):
        with self.engine.connect() as conn:
            n = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE_NAME}")).scalar()
        assert n > 0, "Database table is empty"

    def test_expected_db_columns(self):
        with self.engine.connect() as conn:
            cols = conn.execute(
                text(f"PRAGMA table_info({TABLE_NAME})")
            ).fetchall()
        col_names = {c[1] for c in cols}
        required = {"order_id", "sales", "profit", "category",
                    "region", "order_year", "shipping_days"}
        missing = required - col_names
        assert not missing, f"Missing DB columns: {missing}"

    def test_query_returns_data(self):
        df = pd.read_sql(
            f"SELECT category, SUM(sales) as total_sales "
            f"FROM {TABLE_NAME} GROUP BY category",
            con=self.engine,
        )
        assert len(df) > 0
        assert "total_sales" in df.columns

    def test_total_revenue_positive(self):
        df = pd.read_sql(
            f"SELECT SUM(sales) as rev FROM {TABLE_NAME}", con=self.engine
        )
        assert df["rev"].iloc[0] > 0

    def test_profit_margin_reasonable(self):
        df = pd.read_sql(
            f"SELECT ROUND(SUM(profit)/SUM(sales)*100, 2) AS margin "
            f"FROM {TABLE_NAME}",
            con=self.engine,
        )
        margin = df["margin"].iloc[0]
        assert -50 < margin < 100, f"Unexpected margin: {margin}%"
