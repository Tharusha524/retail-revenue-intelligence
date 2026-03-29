"""
04_cohort_analysis.py — Customer Retention & Cohort Analysis
Builds monthly cohorts, calculates retention rates, and generates heatmaps.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHART_DIR = os.path.join(BASE_DIR, "python", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

df = pd.read_csv(os.path.join(BASE_DIR, "data", "cleaned", "orders_clean.csv"),
                 parse_dates=["order_date"])

print("=" * 55)
print("COHORT ANALYSIS — CUSTOMER RETENTION")
print("=" * 55)

# ── Build cohort table ────────────────────────────────────────
# Cohort = month of customer's FIRST ever purchase
df["order_month"] = df["order_date"].dt.to_period("M")

first_purchase = (
    df.groupby("customer_id")["order_date"]
    .min()
    .reset_index()
    .rename(columns={"order_date": "first_purchase_date"})
)
first_purchase["cohort_month"] = first_purchase["first_purchase_date"].dt.to_period("M")

df = df.merge(first_purchase[["customer_id", "cohort_month"]], on="customer_id")

# Calculate which month (period index) each order falls into
df["cohort_index"] = (
    (df["order_month"].dt.year  - df["cohort_month"].dt.year) * 12 +
    (df["order_month"].dt.month - df["cohort_month"].dt.month)
)

# ── Retention matrix ──────────────────────────────────────────
cohort_data = (
    df.groupby(["cohort_month", "cohort_index"])["customer_id"]
    .nunique()
    .reset_index()
)
cohort_pivot = cohort_data.pivot(
    index="cohort_month", columns="cohort_index", values="customer_id"
)

# Convert to retention % (each row / month-0 value)
cohort_size    = cohort_pivot[0]
retention_pct  = cohort_pivot.divide(cohort_size, axis=0) * 100

print("\n  Cohort Retention Matrix (% of original cohort still purchasing):")
max_cols = min(8, retention_pct.shape[1])
max_rows = min(8, retention_pct.shape[0])
print(retention_pct.round(1).iloc[:max_rows, :max_cols].to_string())

# ── Key retention metrics ─────────────────────────────────────
avg_m1_retention = retention_pct[1].mean() if 1 in retention_pct.columns else 0
avg_m3_retention = retention_pct[3].mean() if 3 in retention_pct.columns else 0
avg_m6_retention = retention_pct[6].mean() if 6 in retention_pct.columns else None

print(f"\n  Average Month-1 Retention:  {avg_m1_retention:.1f}%")
print(f"  Average Month-3 Retention:  {avg_m3_retention:.1f}%")
if avg_m6_retention is not None:
    print(f"  Average Month-6 Retention:  {avg_m6_retention:.1f}%")

# ── Revenue per cohort ────────────────────────────────────────
cohort_revenue = (
    df.groupby(["cohort_month", "cohort_index"])["sales"]
    .sum()
    .reset_index()
    .pivot(index="cohort_month", columns="cohort_index", values="sales")
)
print(f"\n  Avg revenue per cohort in Month 0: ${cohort_revenue[0].mean():,.0f}")
if 3 in cohort_revenue.columns:
    print(f"  Avg revenue per cohort in Month 3: ${cohort_revenue[3].mean():,.0f}")

# ── Business insight ──────────────────────────────────────────
one_time_buyers = (
    df.groupby("customer_id")["order_id"]
    .nunique()
    .reset_index()
)
one_time_pct = (one_time_buyers["order_id"] == 1).mean() * 100
print(f"\n  One-time buyers (only 1 order ever): {one_time_pct:.1f}%")
print(f"  INSIGHT: {one_time_pct:.0f}% of customers never return after first purchase")

# ── Heatmap visualisation ─────────────────────────────────────
# Save for Power BI (Unpivoted/Long format is much easier for Power BI)
cohort_long = retention_pct.reset_index().melt(id_vars="cohort_month", var_name="cohort_index", value_name="retention_pct")
cohort_long.to_csv(os.path.join(BASE_DIR, "data", "cleaned", "cohort_retention.csv"), index=False)
print("  Cohort retention data saved to data/cleaned/cohort_retention.csv")

fig, axes = plt.subplots(1, 2, figsize=(18, 7))

# Limit display for readability
display_rows = min(12, retention_pct.shape[0])
display_cols = min(9, retention_pct.shape[1])

# Heatmap 1: Retention %
retention_display = retention_pct.iloc[:display_rows, :display_cols]
mask = retention_display.isna()
sns.heatmap(
    retention_display,
    annot=True, fmt=".0f", cmap="RdYlGn",
    mask=mask, ax=axes[0],
    linewidths=0.5, cbar_kws={"label": "Retention %"},
    vmin=0, vmax=100
)
axes[0].set_title("Customer Retention by Cohort (%)\nMonth 0 = First Purchase",
                  fontsize=12, fontweight="bold")
axes[0].set_xlabel("Months After First Purchase")
axes[0].set_ylabel("Cohort (First Purchase Month)")

# Heatmap 2: Revenue per cohort
revenue_display = cohort_revenue.iloc[:display_rows, :display_cols]
sns.heatmap(
    revenue_display,
    annot=True, fmt=".0f", cmap="Blues",
    ax=axes[1], linewidths=0.5,
    cbar_kws={"label": "Revenue ($)"}
)
axes[1].set_title("Cohort Revenue ($)\nMonth 0 = First Purchase",
                  fontsize=12, fontweight="bold")
axes[1].set_xlabel("Months After First Purchase")
axes[1].set_ylabel("Cohort (First Purchase Month)")

plt.suptitle("Cohort Analysis — Customer Retention & Revenue",
             fontsize=14, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "cohort_analysis.png"), dpi=180, bbox_inches="tight")
plt.close()
print("  Cohort heatmap saved")
