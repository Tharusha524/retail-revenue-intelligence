"""
01_data_cleaning.py — Professional Data Cleaning & Validation
Loads raw datasets, standardises, validates, and creates derived analytical columns.
Outputs: data/cleaned/orders_clean.csv, data/cleaned/returns_clean.csv
"""

import pandas as pd
import numpy as np
from scipy import stats
import logging
import os

logging.basicConfig(level=logging.INFO, format="%(asctime)s — %(message)s")
log = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(BASE_DIR, "data", "cleaned"), exist_ok=True)

# ── Load both datasets ───────────────────────────────────────
log.info("Loading raw datasets...")
orders  = pd.read_csv(os.path.join(BASE_DIR, "data", "raw", "superstore_sales.csv"),   encoding="latin-1")
returns = pd.read_csv(os.path.join(BASE_DIR, "data", "raw", "superstore_returns.csv"), encoding="latin-1")

# ── Standardise column names ─────────────────────────────────
def clean_cols(df):
    df.columns = (df.columns.str.strip().str.lower()
                  .str.replace(" ", "_").str.replace("-", "_"))
    return df

orders  = clean_cols(orders)
returns = clean_cols(returns)

log.info(f"Orders shape: {orders.shape} | Returns shape: {returns.shape}")

# ── Fix data types ───────────────────────────────────────────
orders["order_date"] = pd.to_datetime(orders["order_date"], dayfirst=True)
orders["ship_date"]  = pd.to_datetime(orders["ship_date"],  dayfirst=True)
orders["sales"]      = pd.to_numeric(orders["sales"],    errors="coerce")
orders["profit"]     = pd.to_numeric(orders["profit"],   errors="coerce")
orders["discount"]   = pd.to_numeric(orders["discount"], errors="coerce")
orders["quantity"]   = pd.to_numeric(orders["quantity"], errors="coerce")

# ── Outlier detection using Z-score ──────────────────────────
# Flag statistical outliers in sales (keep them but flag them)
orders["sales_zscore"] = np.abs(stats.zscore(orders["sales"].fillna(0)))
orders["is_outlier"]   = orders["sales_zscore"] > 3
outlier_count = orders["is_outlier"].sum()
log.info(f"Statistical outliers detected (|z|>3): {outlier_count} rows")

# ── Derived analytical columns ───────────────────────────────
orders["year"]             = orders["order_date"].dt.year
orders["month"]            = orders["order_date"].dt.month
orders["quarter"]          = orders["order_date"].dt.quarter
orders["month_year"]       = orders["order_date"].dt.to_period("M")
orders["days_to_ship"]     = (orders["ship_date"] - orders["order_date"]).dt.days
orders["profit_margin"]    = (orders["profit"] / orders["sales"]).round(4)
orders["revenue_per_unit"] = (orders["sales"] / orders["quantity"]).round(2)
orders["discount_pct"]     = (orders["discount"] * 100).round(1)
orders["is_profitable"]    = orders["profit"] > 0
orders["is_discounted"]    = orders["discount"] > 0

# Business classification bands
orders["discount_band"] = pd.cut(
    orders["discount"],
    bins=[-0.01, 0.0, 0.10, 0.20, 0.30, 1.0],
    labels=["No Discount", "1-10%", "11-20%", "21-30%", "31%+"]
)
orders["margin_band"] = pd.cut(
    orders["profit_margin"],
    bins=[-float("inf"), -0.01, 0.05, 0.15, 0.30, float("inf")],
    labels=["Loss", "Near-Zero (<5%)", "Low (5-15%)", "Healthy (15-30%)", "Excellent (30%+)"]
)
orders["order_size"] = pd.cut(
    orders["sales"],
    bins=[0, 100, 500, 1000, float("inf")],
    labels=["Small", "Medium", "Large", "Enterprise"]
)

# ── Merge with returns data ───────────────────────────────────
# Flag which orders had returns
orders["returned"] = orders["order_id"].isin(
    returns["order_id"].values
).astype(int)

log.info(f"Return rate: {orders['returned'].mean()*100:.1f}% of orders")

# ── Data quality assertions ───────────────────────────────────
assert orders["sales"].isna().sum() == 0,     "Null sales values found"
assert (orders["sales"] > 0).all(),           "Negative/zero sales found"
assert orders["discount"].between(0, 1).all(),"Discount out of 0-1 range"
assert orders["quantity"].min() > 0,          "Invalid quantity found"
log.info("All data quality assertions passed")

# ── Save cleaned datasets ─────────────────────────────────────
orders.to_csv(os.path.join(BASE_DIR, "data", "cleaned", "orders_clean.csv"), index=False)
orders[orders["returned"] == 1].to_csv(
    os.path.join(BASE_DIR, "data", "cleaned", "returns_clean.csv"), index=False
)

# Summary report
print("\n" + "=" * 55)
print("DATA CLEANING SUMMARY")
print("=" * 55)
print(f"  Total orders:         {len(orders):,}")
print(f"  Date range:           {orders['order_date'].min().date()} -> {orders['order_date'].max().date()}")
print(f"  Unique customers:     {orders['customer_id'].nunique():,}")
print(f"  Unique products:      {orders['product_id'].nunique():,}")
print(f"  Total revenue:        ${orders['sales'].sum():,.2f}")
print(f"  Total profit:         ${orders['profit'].sum():,.2f}")
print(f"  Overall margin:       {orders['profit_margin'].mean()*100:.1f}%")
print(f"  Loss-making orders:   {(~orders['is_profitable']).sum():,} ({(~orders['is_profitable']).mean()*100:.1f}%)")
print(f"  Returned orders:      {orders['returned'].sum():,} ({orders['returned'].mean()*100:.1f}%)")
print(f"  Statistical outliers: {outlier_count}")
print("=" * 55)
