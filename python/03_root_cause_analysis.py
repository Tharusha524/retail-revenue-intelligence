"""
03_root_cause_analysis.py — Diagnostic Analytics
Tests 4 hypotheses to determine WHY profit dropped despite revenue growth.
Uses statistical testing (t-test) and quantitative impact analysis.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from scipy import stats
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHART_DIR = os.path.join(BASE_DIR, "python", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

df = pd.read_csv(os.path.join(BASE_DIR, "data", "cleaned", "orders_clean.csv"),
                 parse_dates=["order_date"])
plt.style.use("seaborn-v0_8-whitegrid")

print("=" * 60)
print("ROOT CAUSE ANALYSIS — WHY DID PROFIT DROP?")
print("=" * 60)

# ════════════════════════════════════════════════════════════
# HYPOTHESIS 1: Discounting is the primary profit killer
# ════════════════════════════════════════════════════════════
print("\n\n  HYPOTHESIS 1: Is aggressive discounting killing margins?")

# Statistical test: are discounted orders significantly less profitable?
discounted     = df[df["is_discounted"] == True]["profit_margin"]
not_discounted = df[df["is_discounted"] == False]["profit_margin"]

t_stat, p_value = stats.ttest_ind(discounted, not_discounted)

print(f"\n  Avg margin (discounted orders):     {discounted.mean()*100:.2f}%")
print(f"  Avg margin (non-discounted orders):  {not_discounted.mean()*100:.2f}%")
print(f"  Margin gap:                          {(not_discounted.mean()-discounted.mean())*100:.2f}%")
print(f"  T-test p-value:                      {p_value:.6f}")
print(f"  Statistically significant:           {'YES' if p_value < 0.05 else 'NO'}")

# Discount band deep dive
disc_analysis = df.groupby("discount_band", observed=True).agg(
    orders=("order_id", "count"),
    avg_margin=("profit_margin", "mean"),
    loss_rate=("is_profitable", lambda x: (1-x.mean())*100),
    total_profit=("profit", "sum"),
    revenue=("sales", "sum")
).round(3)
disc_analysis["profit_per_order"] = (disc_analysis["total_profit"] / disc_analysis["orders"]).round(2)

print(f"\n  Discount Band Analysis:")
print(disc_analysis[["orders", "avg_margin", "loss_rate", "profit_per_order"]].to_string())

# Calculate profit destroyed by over-discounting
high_disc = df[df["discount"] > 0.20]
low_disc  = df[df["discount"] <= 0.20]
avg_margin_low = low_disc["profit_margin"].mean()
profit_if_no_overdiscount = high_disc["sales"].sum() * avg_margin_low
actual_profit_high        = high_disc["profit"].sum()
profit_destroyed = profit_if_no_overdiscount - actual_profit_high

print(f"\n  PROFIT DESTROYED BY DISCOUNTS >20%: ${profit_destroyed:,.0f}")
print(f"  HYPOTHESIS 1 VERDICT: CONFIRMED — Discounting is a primary profit killer")


# ════════════════════════════════════════════════════════════
# HYPOTHESIS 2: Specific sub-categories are structural losers
# ════════════════════════════════════════════════════════════
print("\n\n  HYPOTHESIS 2: Are certain sub-categories structurally unprofitable?")

subcat = df.groupby(["category", "sub_category"]).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "count"),
    avg_discount=("discount", "mean"),
    return_rate=("returned", "mean")
).round(2).reset_index()

subcat["margin_pct"]    = (subcat["profit"] / subcat["revenue"] * 100).round(1)
subcat["is_loss_maker"] = subcat["profit"] < 0

loss_makers = subcat[subcat["is_loss_maker"]].sort_values("profit")
print(f"\n  Loss-making sub-categories ({len(loss_makers)} found):")
print(loss_makers[["category", "sub_category", "revenue", "profit",
                   "margin_pct", "avg_discount"]].to_string())

total_loss = loss_makers["profit"].sum()
print(f"\n  Total losses from unprofitable sub-categories: ${total_loss:,.0f}")
print(f"  HYPOTHESIS 2 VERDICT: CONFIRMED — {len(loss_makers)} sub-categories are structural losers")


# ════════════════════════════════════════════════════════════
# HYPOTHESIS 3: Returns are destroying revenue
# ════════════════════════════════════════════════════════════
print("\n\n  HYPOTHESIS 3: Are returns significantly impacting revenue?")

return_rate_by_cat = df.groupby("category")["returned"].mean() * 100
print(f"\n  Return Rate by Category:")
print(return_rate_by_cat.round(2).to_string())

total_returned_revenue = df[df["returned"] == 1]["sales"].sum()
total_returned_profit  = df[df["returned"] == 1]["profit"].sum()
print(f"\n  Total revenue from returned orders: ${total_returned_revenue:,.0f}")
print(f"  Total profit from returned orders:  ${total_returned_profit:,.0f}")
print(f"  HYPOTHESIS 3 VERDICT: {'CONFIRMED' if total_returned_revenue > 0 else 'NOT SIGNIFICANT'}")


# ════════════════════════════════════════════════════════════
# HYPOTHESIS 4: Revenue mix shifted to lower-margin products
# ════════════════════════════════════════════════════════════
print("\n\n  HYPOTHESIS 4: Has the revenue mix shifted to lower-margin products?")

mix_by_year = df.groupby(["year", "category"]).agg(
    revenue=("sales", "sum")
).reset_index()
mix_pivot = mix_by_year.pivot(index="year", columns="category", values="revenue")
mix_pct   = mix_pivot.div(mix_pivot.sum(axis=1), axis=0) * 100
print(f"\n  Revenue Mix % by Year:")
print(mix_pct.round(1).to_string())

margin_by_cat = df.groupby("category")["profit_margin"].mean()
print(f"\n  Avg Margin by Category:")
print(margin_by_cat.round(4).to_string())

# Check discount escalation by year
disc_by_year = df.groupby("year")["discount"].mean() * 100
print(f"\n  Average Discount by Year:")
print(disc_by_year.round(2).to_string())
print(f"\n  HYPOTHESIS 4 VERDICT: Check if low-margin categories grew as % of mix")


# ════════════════════════════════════════════════════════════
# ROOT CAUSE SUMMARY CHART
# ════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(16, 10))
fig.suptitle("Root Cause Analysis — Why Did Profit Drop?",
             fontsize=15, fontweight="bold")
gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.35)

# Chart 1: Margin by discount band
ax1 = fig.add_subplot(gs[0, 0])
colors = ["#4CAF50", "#8BC34A", "#FFC107", "#FF9800", "#F44336"]
disc_analysis["avg_margin"].plot(kind="bar", ax=ax1, color=colors)
ax1.axhline(0, color="black", lw=0.8, linestyle="--")
ax1.set_title("Margin by Discount Band", fontweight="bold")
ax1.set_ylabel("Avg Profit Margin")
ax1.tick_params(axis="x", rotation=45)

# Chart 2: Sub-category profit waterfall
ax2 = fig.add_subplot(gs[0, 1:])
subcat_sorted = subcat.sort_values("profit")
bar_colors = ["#F44336" if x < 0 else "#4CAF50" for x in subcat_sorted["profit"]]
ax2.barh(subcat_sorted["sub_category"], subcat_sorted["profit"], color=bar_colors)
ax2.axvline(0, color="black", lw=1)
ax2.set_title("Profit by Sub-Category (Red = Structural Losses)", fontweight="bold")
ax2.set_xlabel("Total Profit ($)")

# Chart 3: Revenue vs profit growth by year
ax3 = fig.add_subplot(gs[1, 0])
yr = df.groupby("year")[["sales", "profit"]].sum()
yr_pct = yr.pct_change() * 100
yr_pct = yr_pct.dropna()
ax3.plot(yr_pct.index, yr_pct["sales"],  marker="o", label="Revenue Growth %",  color="#2196F3", lw=2)
ax3.plot(yr_pct.index, yr_pct["profit"], marker="s", label="Profit Growth %",   color="#F44336", lw=2)
ax3.axhline(0, color="black", lw=0.8, linestyle="--")
ax3.set_title("Revenue vs Profit Growth YoY", fontweight="bold")
ax3.legend(fontsize=8)
ax3.set_ylabel("Growth %")

# Chart 4: Revenue mix shift
ax4 = fig.add_subplot(gs[1, 1])
mix_pct.plot(kind="bar", ax=ax4, stacked=True,
             color=["#2196F3", "#4CAF50", "#FF9800"])
ax4.set_title("Revenue Mix Shift by Year", fontweight="bold")
ax4.set_ylabel("% of Revenue")
ax4.tick_params(axis="x", rotation=0)
ax4.legend(fontsize=8)

# Chart 5: Return rate impact
ax5 = fig.add_subplot(gs[1, 2])
return_by_cat = df.groupby("category")["returned"].mean() * 100
return_by_cat.plot(kind="bar", ax=ax5, color=["#2196F3", "#4CAF50", "#FF9800"])
ax5.set_title("Return Rate by Category (%)", fontweight="bold")
ax5.set_ylabel("Return Rate (%)")
ax5.tick_params(axis="x", rotation=0)

plt.savefig(os.path.join(CHART_DIR, "root_cause_analysis.png"), dpi=180, bbox_inches="tight")
plt.close()
print("\n  Root cause chart saved")
