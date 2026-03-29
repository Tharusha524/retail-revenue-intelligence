"""
05_regression_analysis.py — What DRIVES Profit Margin?
OLS regression for interpretable coefficients + Random Forest for feature importance.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.preprocessing import LabelEncoder
import statsmodels.api as sm
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHART_DIR = os.path.join(BASE_DIR, "python", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

df = pd.read_csv(os.path.join(BASE_DIR, "data", "cleaned", "orders_clean.csv"),
                 parse_dates=["order_date"])

print("=" * 60)
print("REGRESSION ANALYSIS — WHAT DRIVES PROFIT MARGIN?")
print("=" * 60)

# ── Feature engineering ───────────────────────────────────────
df_model = df.copy()

# Encode categorical variables
le_cat  = LabelEncoder()
le_seg  = LabelEncoder()
le_reg  = LabelEncoder()
le_ship = LabelEncoder()

df_model["category_enc"]  = le_cat.fit_transform(df["category"])
df_model["segment_enc"]   = le_seg.fit_transform(df["segment"])
df_model["region_enc"]    = le_reg.fit_transform(df["region"])
df_model["ship_mode_enc"] = le_ship.fit_transform(df["ship_mode"])

# ── Statsmodels: interpretable coefficients ───────────────────
features_sm = ["discount", "quantity", "days_to_ship",
               "category_enc", "segment_enc", "region_enc", "returned"]
X_sm = df_model[features_sm].fillna(0)
y_sm = df_model["profit_margin"]

X_sm_const = sm.add_constant(X_sm)
ols_model  = sm.OLS(y_sm, X_sm_const).fit()

print("\n  OLS Regression Results (Profit Margin Drivers):")
print(f"  R-squared:      {ols_model.rsquared:.4f}")
print(f"  Adj R-squared:  {ols_model.rsquared_adj:.4f}")
print(f"\n  Coefficients (sorted by impact):")

coef_df = pd.DataFrame({
    "feature":     features_sm,
    "coefficient": ols_model.params[1:].values,
    "p_value":     ols_model.pvalues[1:].values
}).sort_values("coefficient")

coef_df["significant"] = coef_df["p_value"] < 0.05
print(coef_df.to_string(index=False))

print(f"\n  KEY FINDING:")
disc_coef = coef_df[coef_df["feature"] == "discount"]["coefficient"].values[0]
disc_pval = coef_df[coef_df["feature"] == "discount"]["p_value"].values[0]
print(f"  Each 10% increase in discount -> {disc_coef*0.10*100:.1f}% change in profit margin")
print(f"  Discount is statistically significant: {disc_pval < 0.05}")


# ── Random Forest: feature importance ────────────────────────
print("\n\n  Random Forest — Feature Importance:")
features_rf = ["discount", "quantity", "days_to_ship", "sales",
               "category_enc", "segment_enc", "region_enc",
               "ship_mode_enc", "returned"]
X = df_model[features_rf].fillna(0)
y = df_model["profit_margin"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
y_pred = rf.predict(X_test)

print(f"  R-squared Score:  {r2_score(y_test, y_pred):.4f}")
print(f"  MAE:              {mean_absolute_error(y_test, y_pred):.4f}")

importance = pd.DataFrame({
    "feature":    features_rf,
    "importance": rf.feature_importances_
}).sort_values("importance", ascending=False)

print(f"\n  Feature Importance Ranking:")
print(importance.to_string(index=False))

print(f"\n  Most important driver: {importance.iloc[0]['feature']}")
print(f"  Explains {importance.iloc[0]['importance']*100:.1f}% of profit margin variance")


# ── Visualisation ─────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

# Chart 1: Feature importance
axes[0].barh(importance["feature"], importance["importance"], color="#2196F3")
axes[0].set_title("Feature Importance\n(Random Forest)", fontweight="bold")
axes[0].set_xlabel("Importance")

# Chart 2: Discount vs margin scatter with regression line
sample = df.sample(min(2000, len(df)), random_state=42)
axes[1].scatter(sample["discount"], sample["profit_margin"],
                alpha=0.3, s=15, color="#FF9800")
z = np.polyfit(sample["discount"], sample["profit_margin"], 1)
p = np.poly1d(z)
x_line = np.linspace(0, sample["discount"].max(), 100)
axes[1].plot(x_line, p(x_line), "r-", linewidth=2, label="Trend")
axes[1].axhline(0, color="black", lw=0.8, linestyle="--")
axes[1].set_title("Discount vs Profit Margin\n(Each dot = 1 order)", fontweight="bold")
axes[1].set_xlabel("Discount %")
axes[1].set_ylabel("Profit Margin")
axes[1].legend()

# Chart 3: OLS coefficient chart
sig_coef = coef_df[coef_df["significant"]]
if len(sig_coef) > 0:
    colors_c = ["#F44336" if x < 0 else "#4CAF50" for x in sig_coef["coefficient"]]
    axes[2].barh(sig_coef["feature"], sig_coef["coefficient"], color=colors_c)
    axes[2].axvline(0, color="black", lw=0.8)
axes[2].set_title("OLS Coefficients\n(Significant Drivers Only)", fontweight="bold")
axes[2].set_xlabel("Coefficient (impact on profit margin)")

plt.suptitle("Regression Analysis — What Drives Profit Margin?",
             fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "regression_analysis.png"), dpi=180, bbox_inches="tight")
plt.close()
print("  Regression analysis chart saved")
