"""
07_business_case.py — Prescriptive Analytics
3 prioritised actions with quantified ROI to recover lost profit.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHART_DIR = os.path.join(BASE_DIR, "python", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

df = pd.read_csv(os.path.join(BASE_DIR, "data", "cleaned", "orders_clean.csv"),
                 parse_dates=["order_date"])

print("=" * 65)
print("BUSINESS CASE — 3 ACTIONS TO RECOVER LOST PROFIT")
print("=" * 65)

total_revenue = df["sales"].sum()
total_profit  = df["profit"].sum()
current_margin = total_profit / total_revenue

# ══════════════════════════════════════════════════════════════
# ACTION 1: Cap discounts at 20% for Furniture & Office Supplies
# ══════════════════════════════════════════════════════════════
print("\n\n  ACTION 1: Cap discounts at 20% for non-Technology products")

over_disc = df[(df["discount"] > 0.20) & (df["category"] != "Technology")]
viable_margin = df[(df["discount"] <= 0.20)]["profit_margin"].mean()

current_profit_od    = over_disc["profit"].sum()
potential_profit_od  = over_disc["sales"].sum() * viable_margin
action1_uplift       = potential_profit_od - current_profit_od
action1_orders       = len(over_disc)

print(f"  Orders affected:              {action1_orders:,}")
print(f"  Current profit (these orders): ${current_profit_od:,.0f}")
print(f"  Expected profit (capped):      ${potential_profit_od:,.0f}")
print(f"  PROFIT UPLIFT:                 ${action1_uplift:,.0f}")
print(f"  Implementation cost:           $0 (pricing policy change only)")
print(f"  ROI:                           Infinite (no cost)")


# ══════════════════════════════════════════════════════════════
# ACTION 2: Discontinue or re-price Tables sub-category
# ══════════════════════════════════════════════════════════════
print("\n\n  ACTION 2: Re-price Tables to achieve 5% margin (currently negative)")

tables = df[df["sub_category"] == "Tables"]
tables_revenue   = tables["sales"].sum()
tables_profit    = tables["profit"].sum()
tables_margin    = tables_profit / tables_revenue
target_margin    = 0.05
action2_uplift   = tables_revenue * (target_margin - tables_margin)
required_price_increase = abs(tables_margin - target_margin) * 100

print(f"  Current Tables revenue:  ${tables_revenue:,.0f}")
print(f"  Current Tables profit:   ${tables_profit:,.0f}")
print(f"  Current Tables margin:   {tables_margin*100:.1f}%")
print(f"  Target margin:           {target_margin*100:.1f}%")
print(f"  Required price increase: {required_price_increase:.1f}%")
print(f"  PROFIT UPLIFT:           ${action2_uplift:,.0f}")
print(f"  Risk:                    Medium — may reduce Tables volume 10-15%")
risk_adj_uplift2 = action2_uplift * 0.85   # 15% volume risk
print(f"  Risk-adjusted uplift:    ${risk_adj_uplift2:,.0f}")


# ══════════════════════════════════════════════════════════════
# ACTION 3: Re-engage At-Risk customers (churn prevention)
# ══════════════════════════════════════════════════════════════
print("\n\n  ACTION 3: Re-engage At-Risk customers with targeted campaign")

snapshot_date = df["order_date"].max() + pd.Timedelta(days=1)
rfm = df.groupby("customer_id").agg(
    last_order=("order_date", "max"),
    total_revenue=("sales", "sum"),
    order_count=("order_id", "nunique")
).reset_index()
rfm["days_inactive"] = (snapshot_date - rfm["last_order"]).dt.days

at_risk = rfm[(rfm["days_inactive"] >= 90) & (rfm["days_inactive"] < 365)]
at_risk_revenue     = at_risk["total_revenue"].sum()
avg_order_val       = df["sales"].mean()
win_back_rate       = 0.15          # Industry avg: 15% of at-risk customers re-engage
campaign_cost_per_c = 5             # Email + small offer: ~$5 per customer
campaign_total_cost = len(at_risk) * campaign_cost_per_c
expected_revenue    = len(at_risk) * win_back_rate * avg_order_val * 2   # 2 orders avg
expected_profit     = expected_revenue * current_margin
action3_uplift      = expected_profit - campaign_total_cost

print(f"  At-risk customers (90-365 days inactive): {len(at_risk):,}")
print(f"  Their historical revenue:                 ${at_risk_revenue:,.0f}")
print(f"  Expected win-back rate:                   {win_back_rate*100:.0f}%")
print(f"  Campaign cost:                            ${campaign_total_cost:,.0f}")
print(f"  Expected profit from re-engaged:          ${expected_profit:,.0f}")
print(f"  NET PROFIT UPLIFT:                        ${action3_uplift:,.0f}")
if campaign_total_cost > 0:
    print(f"  ROI:                                      {(expected_profit/campaign_total_cost-1)*100:.0f}%")

# ── Save RFM data ─────────────────────────────────────────
rfm["rfm_segment"] = pd.cut(
    rfm["days_inactive"],
    bins=[-1, 30, 90, 180, 365, float("inf")],
    labels=["Active", "Warm", "At Risk", "Dormant", "Lost"]
)
rfm.to_csv(os.path.join(BASE_DIR, "data", "cleaned", "rfm_segments.csv"), index=False)
print("  RFM segments saved to data/cleaned/rfm_segments.csv")


# ══════════════════════════════════════════════════════════════
# BUSINESS CASE SUMMARY
# ══════════════════════════════════════════════════════════════
total_uplift = action1_uplift + risk_adj_uplift2 + action3_uplift

print("\n\n" + "=" * 65)
print("BUSINESS CASE SUMMARY — PRIORITISED RECOMMENDATIONS")
print("=" * 65)
print(f"{'Action':<45} {'Uplift':>10} {'Effort':>8}")
print("-" * 65)
print(f"{'1. Cap discounts >20% (non-Technology)':<45} ${action1_uplift:>9,.0f} {'Low':>8}")
print(f"{'2. Re-price Tables sub-category':<45} ${risk_adj_uplift2:>9,.0f} {'Medium':>8}")
print(f"{'3. At-Risk customer re-engagement':<45} ${action3_uplift:>9,.0f} {'Medium':>8}")
print("-" * 65)
print(f"{'TOTAL PROFIT RECOVERY OPPORTUNITY':<45} ${total_uplift:>9,.0f}")
print(f"{'Current annual profit':<45} ${total_profit:>9,.0f}")
print(f"{'Profit improvement %':<45} {total_uplift/total_profit*100:>9.1f}%")
print("=" * 65)


# ── Business case chart ───────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Chart 1: Profit uplift by action
actions  = ["Cap Discounts\n>20%", "Re-price Tables", "Re-engage\nAt-Risk Customers"]
uplifts  = [action1_uplift, risk_adj_uplift2, action3_uplift]
colors   = ["#2196F3", "#4CAF50", "#FF9800"]
bars = axes[0].bar(actions, uplifts, color=colors, width=0.5, edgecolor="white")
axes[0].set_title("Profit Recovery by Action", fontsize=12, fontweight="bold")
axes[0].set_ylabel("Profit Uplift ($)")
axes[0].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x:,.0f}"))
for bar, val in zip(bars, uplifts):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 500,
                 f"${val:,.0f}", ha="center", fontweight="bold", fontsize=10)

# Chart 2: Current vs optimised profit waterfall
categories_list = ["Current\nProfit", "Action 1\n(Discounts)", "Action 2\n(Tables)",
                   "Action 3\n(Churn)", "Optimised\nProfit"]
cumulative = [total_profit, total_profit + action1_uplift,
              total_profit + action1_uplift + risk_adj_uplift2,
              total_profit + total_uplift,
              total_profit + total_uplift]

bar_colors = ["#1565C0", "#4CAF50", "#4CAF50", "#4CAF50", "#0D47A1"]
axes[1].bar(categories_list, cumulative, color=bar_colors, width=0.5, edgecolor="white")
axes[1].set_title("Profit Waterfall — Current vs Optimised",
                  fontsize=12, fontweight="bold")
axes[1].set_ylabel("Cumulative Profit ($)")
axes[1].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x:,.0f}"))
for i, (cat, val) in enumerate(zip(categories_list, cumulative)):
    axes[1].text(i, val + 200, f"${val:,.0f}", ha="center", fontsize=9, fontweight="bold")

plt.suptitle(f"Business Case — ${total_uplift:,.0f} Profit Recovery Opportunity",
             fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "business_case.png"), dpi=180, bbox_inches="tight")
plt.close()
print("  Business case chart saved")
