"""
02_eda.py — Exploratory Data Analysis
Revenue/profit trends, category breakdowns, regional analysis, distributions.
Outputs: Charts saved to python/charts/
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHART_DIR = os.path.join(BASE_DIR, "python", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

df = pd.read_csv(os.path.join(BASE_DIR, "data", "cleaned", "orders_clean.csv"),
                 parse_dates=["order_date"])

plt.style.use("seaborn-v0_8-whitegrid")
sns.set_palette("husl")

print("=" * 55)
print("EXPLORATORY DATA ANALYSIS")
print("=" * 55)

# ── 1. Revenue & Profit Trends ────────────────────────────────
print("\n1. Year-over-Year Summary:")
yr = df.groupby("year").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "count"),
    customers=("customer_id", "nunique"),
    avg_discount=("discount", "mean")
).round(2)
yr["margin_%"] = (yr["profit"] / yr["revenue"] * 100).round(1)
yr["yoy_rev_%"] = yr["revenue"].pct_change().mul(100).round(1)
yr["yoy_prof_%"] = yr["profit"].pct_change().mul(100).round(1)
print(yr.to_string())

# ── 2. Monthly Trends ─────────────────────────────────────────
monthly = df.groupby(df["order_date"].dt.to_period("M")).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "count"),
    avg_discount=("discount", "mean")
).reset_index()
monthly["order_date"] = monthly["order_date"].dt.to_timestamp()

# ── 3. Category Analysis ──────────────────────────────────────
print("\n2. Category Summary:")
cat_summary = df.groupby("category").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "count"),
    avg_discount=("discount", "mean"),
    return_rate=("returned", "mean")
).round(2)
cat_summary["margin_%"] = (cat_summary["profit"] / cat_summary["revenue"] * 100).round(1)
print(cat_summary.to_string())

# ── 4. Sub-Category Analysis ──────────────────────────────────
print("\n3. Sub-Category Summary:")
subcat = df.groupby(["category", "sub_category"]).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    avg_discount=("discount", "mean")
).round(2).reset_index()
subcat["margin_%"] = (subcat["profit"] / subcat["revenue"] * 100).round(1)
subcat = subcat.sort_values("profit", ascending=False)
print(subcat.to_string())

# ── 5. Regional Analysis ──────────────────────────────────────
print("\n4. Region Summary:")
region_summary = df.groupby("region").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "count")
).round(2)
region_summary["margin_%"] = (region_summary["profit"] / region_summary["revenue"] * 100).round(1)
print(region_summary.to_string())

# ── 6. Segment Analysis ───────────────────────────────────────
print("\n5. Segment Summary:")
seg_summary = df.groupby("segment").agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    customers=("customer_id", "nunique")
).round(2)
seg_summary["avg_revenue_per_customer"] = (seg_summary["revenue"] / seg_summary["customers"]).round(2)
print(seg_summary.to_string())


# ════════════════════════════════════════════════════════════
# CHART 1: Comprehensive EDA Overview (4-panel)
# ════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(18, 12))
fig.suptitle("Exploratory Data Analysis — Retail Revenue Intelligence",
             fontsize=15, fontweight="bold")
gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.35, wspace=0.3)

# Panel 1: Monthly Revenue & Profit
ax1 = fig.add_subplot(gs[0, 0])
ax1.plot(monthly["order_date"], monthly["revenue"],
         label="Revenue", color="#2196F3", linewidth=2)
ax1.plot(monthly["order_date"], monthly["profit"],
         label="Profit", color="#F44336", linewidth=2)
ax1.fill_between(monthly["order_date"], monthly["profit"], alpha=0.15, color="#F44336")
ax1.axhline(0, color="black", lw=0.8, linestyle="--")
ax1.set_title("Monthly Revenue & Profit Trend", fontweight="bold")
ax1.set_ylabel("Amount ($)")
ax1.legend(fontsize=9)
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x:,.0f}"))

# Panel 2: Revenue by Category (stacked by year)
ax2 = fig.add_subplot(gs[0, 1])
cat_yr = df.groupby(["year", "category"])["sales"].sum().reset_index()
cat_yr_pivot = cat_yr.pivot(index="year", columns="category", values="sales")
cat_yr_pivot.plot(kind="bar", stacked=True, ax=ax2,
                  color=["#2196F3", "#4CAF50", "#FF9800"])
ax2.set_title("Revenue by Category & Year", fontweight="bold")
ax2.set_ylabel("Revenue ($)")
ax2.tick_params(axis="x", rotation=0)
ax2.legend(fontsize=9)
ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x:,.0f}"))

# Panel 3: Profit by Sub-Category
ax3 = fig.add_subplot(gs[1, 0])
subcat_sorted = subcat.sort_values("profit")
bar_colors = ["#F44336" if x < 0 else "#4CAF50" for x in subcat_sorted["profit"]]
ax3.barh(subcat_sorted["sub_category"], subcat_sorted["profit"], color=bar_colors)
ax3.axvline(0, color="black", lw=1)
ax3.set_title("Profit by Sub-Category (Red = Loss)", fontweight="bold")
ax3.set_xlabel("Total Profit ($)")

# Panel 4: Revenue by Region
ax4 = fig.add_subplot(gs[1, 1])
region_data = df.groupby("region")["sales"].sum().sort_values(ascending=False)
bars = ax4.bar(region_data.index, region_data.values,
               color=["#2196F3", "#4CAF50", "#FF9800", "#9C27B0"], width=0.5)
ax4.set_title("Revenue by Region", fontweight="bold")
ax4.set_ylabel("Revenue ($)")
ax4.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x:,.0f}"))
for bar in bars:
    ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
             f"${bar.get_height():,.0f}", ha="center", va="bottom", fontsize=9)

plt.savefig(os.path.join(CHART_DIR, "eda_overview.png"), dpi=180, bbox_inches="tight")
plt.close()
print("\n  Chart saved: eda_overview.png")


# ════════════════════════════════════════════════════════════
# CHART 2: Distributions & Correlations
# ════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Distributions & Correlations", fontsize=14, fontweight="bold")

# Sales distribution
axes[0, 0].hist(df["sales"], bins=50, color="#2196F3", edgecolor="white", alpha=0.8)
axes[0, 0].set_title("Sales Distribution", fontweight="bold")
axes[0, 0].set_xlabel("Sales ($)")
axes[0, 0].set_ylabel("Frequency")
axes[0, 0].axvline(df["sales"].median(), color="red", linestyle="--", label=f"Median: ${df['sales'].median():.0f}")
axes[0, 0].legend()

# Profit margin distribution
axes[0, 1].hist(df["profit_margin"], bins=50, color="#4CAF50", edgecolor="white", alpha=0.8)
axes[0, 1].set_title("Profit Margin Distribution", fontweight="bold")
axes[0, 1].set_xlabel("Profit Margin")
axes[0, 1].set_ylabel("Frequency")
axes[0, 1].axvline(0, color="red", linestyle="--", label="Break-even")
axes[0, 1].legend()

# Discount distribution
axes[1, 0].hist(df["discount"], bins=20, color="#FF9800", edgecolor="white", alpha=0.8)
axes[1, 0].set_title("Discount Distribution", fontweight="bold")
axes[1, 0].set_xlabel("Discount (%)")
axes[1, 0].set_ylabel("Frequency")

# Correlation heatmap
corr_cols = ["sales", "profit", "discount", "quantity", "profit_margin", "days_to_ship"]
corr_matrix = df[corr_cols].corr()
sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="RdYlBu_r",
            ax=axes[1, 1], center=0, square=True,
            linewidths=0.5, cbar_kws={"shrink": 0.8})
axes[1, 1].set_title("Correlation Matrix", fontweight="bold")

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "distributions.png"), dpi=180, bbox_inches="tight")
plt.close()
print("  Chart saved: distributions.png")


# ════════════════════════════════════════════════════════════
# CHART 3: Quarterly Analysis
# ════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Quarterly Analysis", fontsize=14, fontweight="bold")

# Revenue by quarter
qtr = df.groupby(["year", "quarter"]).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum")
).reset_index()
qtr["label"] = qtr["year"].astype(str) + " Q" + qtr["quarter"].astype(str)

axes[0].bar(qtr["label"], qtr["revenue"], color="#2196F3", alpha=0.8, label="Revenue")
axes[0].bar(qtr["label"], qtr["profit"], color="#4CAF50", alpha=0.8, label="Profit")
axes[0].set_title("Revenue & Profit by Quarter", fontweight="bold")
axes[0].set_ylabel("Amount ($)")
axes[0].tick_params(axis="x", rotation=45)
axes[0].legend()
axes[0].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x:,.0f}"))

# Margin trend by quarter
qtr["margin"] = qtr["profit"] / qtr["revenue"] * 100
axes[1].plot(qtr["label"], qtr["margin"], marker="o", color="#F44336", linewidth=2)
axes[1].axhline(0, color="black", lw=0.8, linestyle="--")
axes[1].set_title("Profit Margin Trend by Quarter", fontweight="bold")
axes[1].set_ylabel("Margin (%)")
axes[1].tick_params(axis="x", rotation=45)

plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "quarterly_analysis.png"), dpi=180, bbox_inches="tight")
plt.close()
print("  Chart saved: quarterly_analysis.png")

print("\n  EDA complete — all charts saved to python/charts/")
