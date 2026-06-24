"""
tests/test_cleaning.py
----------------------
Unit tests for the data_cleaning pipeline.
Run:  python -m pytest tests/ -v
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
import numpy as np
import pytest

from data.scripts.data_cleaning import clean_data
from config import cfg


# ── helpers ────────────────────────────────────────────────────────────────────
def _load_cleaned() -> pd.DataFrame:
    """Return the cleaned DataFrame (run cleaning if output missing)."""
    if not cfg.PROCESSED_DATA_PATH.exists():
        clean_data()
    return pd.read_csv(cfg.PROCESSED_DATA_PATH)


# ── tests ──────────────────────────────────────────────────────────────────────
class TestCleanedData:

    @pytest.fixture(scope="class", autouse=True)
    def df(self, request):
        request.cls.df = _load_cleaned()

    def test_not_empty(self):
        assert len(self.df) > 0, "Cleaned data is empty"

    def test_expected_columns(self):
        required = {
            "order_id", "order_date", "ship_date", "sales", "profit",
            "discount", "quantity", "category", "sub_category", "region",
            "segment", "customer_id",
            # engineered
            "shipping_days", "profit_margin", "is_profitable",
            "order_year", "order_month", "order_quarter", "order_month_name",
            "high_discount", "revenue_per_unit",
        }
        missing = required - set(self.df.columns)
        assert not missing, f"Missing columns: {missing}"

    def test_no_duplicate_rows(self):
        dupes = self.df.duplicated().sum()
        assert dupes == 0, f"Found {dupes} duplicate rows"

    def test_sales_non_negative(self):
        neg = (self.df["sales"] < 0).sum()
        assert neg == 0, f"Found {neg} negative sales values"

    def test_discount_range(self):
        bad = self.df[(self.df["discount"] < 0) | (self.df["discount"] > 1)]
        assert len(bad) == 0, f"Discount out of [0,1] range in {len(bad)} rows"

    def test_quantity_positive(self):
        bad = (self.df["quantity"] <= 0).sum()
        assert bad == 0, f"Found {bad} rows with non-positive quantity"

    def test_shipping_days_non_negative(self):
        bad = (self.df["shipping_days"] < 0).sum()
        assert bad == 0, f"Found {bad} rows with negative shipping days"

    def test_profit_margin_calculated(self):
        sample = self.df[self.df["sales"] != 0].head(100)
        expected = (sample["profit"] / sample["sales"]).round(4)
        assert (sample["profit_margin"] == expected).all(), \
            "profit_margin calculation is incorrect"

    def test_order_year_range(self):
        years = self.df["order_year"].dropna().unique()
        assert all(2010 <= y <= 2030 for y in years), \
            f"Unexpected year values: {sorted(years)}"

    def test_is_profitable_binary(self):
        assert set(self.df["is_profitable"].unique()).issubset({0, 1}), \
            "is_profitable must only contain 0 or 1"

    def test_high_discount_binary(self):
        assert set(self.df["high_discount"].unique()).issubset({0, 1}), \
            "high_discount must only contain 0 or 1"

    def test_month_name_valid(self):
        valid = {"Jan","Feb","Mar","Apr","May","Jun",
                 "Jul","Aug","Sep","Oct","Nov","Dec"}
        actual = set(self.df["order_month_name"].dropna().unique())
        assert actual.issubset(valid), f"Invalid month names: {actual - valid}"

    def test_no_null_critical_cols(self):
        for col in ["order_id", "sales", "profit", "category", "region"]:
            nulls = self.df[col].isna().sum()
            assert nulls == 0, f"Column '{col}' has {nulls} null values"
