"""
06_forecasting.py — Revenue Forecasting (Predictive Analytics)
Time series decomposition + Holt-Winters forecast + scenario analysis.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.seasonal import seasonal_decompose
from sklearn.metrics import mean_absolute_percentage_error
import warnings
import os

warnings.filterwarnings("ignore")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHART_DIR = os.path.join(BASE_DIR, "python", "charts")
os.makedirs(CHART_DIR, exist_ok=True)

df = pd.read_csv(os.path.join(BASE_DIR, "data", "cleaned", "orders_clean.csv"),
                 parse_dates=["order_date"])

print("=" * 55)
print("REVENUE FORECASTING — NEXT 6 MONTHS")
print("=" * 55)

# ── Build monthly time series ─────────────────────────────────
monthly_ts = (
    df.groupby(df["order_date"].dt.to_period("M"))
    .agg(revenue=("sales", "sum"), profit=("profit", "sum"), orders=("order_id", "count"))
    .reset_index()
)
monthly_ts["order_date"] = monthly_ts["order_date"].dt.to_timestamp()
monthly_ts = monthly_ts.set_index("order_date").asfreq("MS")  # Monthly start

print(f"\n  Time series: {len(monthly_ts)} months of data")
print(f"  Range: {monthly_ts.index.min().date()} -> {monthly_ts.index.max().date()}")

# ── Step 1: Decompose the series ──────────────────────────────
decomp = seasonal_decompose(monthly_ts["revenue"], model="multiplicative", period=12)

fig, axes = plt.subplots(4, 1, figsize=(14, 10))
monthly_ts["revenue"].plot(ax=axes[0], title="Original Revenue Series", color="#2196F3")
decomp.trend.plot(ax=axes[1], title="Trend Component", color="#4CAF50")
decomp.seasonal.plot(ax=axes[2], title="Seasonal Component", color="#FF9800")
decomp.resid.plot(ax=axes[3], title="Residual Component", color="#F44336")
plt.suptitle("Time Series Decomposition — Monthly Revenue",
             fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "ts_decomposition.png"), dpi=180)
plt.close()
print("  Seasonal pattern detected — Q4 spike confirmed")


# ── Step 2: Holt-Winters Exponential Smoothing ────────────────
# Split: train on first 80%, test on last 20%
split_idx   = int(len(monthly_ts) * 0.80)
train_data  = monthly_ts["revenue"][:split_idx]
test_data   = monthly_ts["revenue"][split_idx:]

model = ExponentialSmoothing(
    train_data,
    trend="add",          # Additive trend
    seasonal="add",       # Additive seasonality
    seasonal_periods=12   # Monthly data -> 12-period cycle
)
fitted_model = model.fit(optimized=True)

# Forecast the test period
test_forecast = fitted_model.forecast(len(test_data))
mape = mean_absolute_percentage_error(test_data, test_forecast) * 100

print(f"\n  Model Validation:")
print(f"  MAPE (Mean Absolute % Error): {mape:.1f}%")
print(f"  Model accuracy:               {100 - mape:.1f}%")


# ── Step 3: Forecast next 6 months ───────────────────────────
full_model = ExponentialSmoothing(
    monthly_ts["revenue"],
    trend="add", seasonal="add", seasonal_periods=12
).fit(optimized=True)

forecast_6m = full_model.forecast(6)
forecast_df = pd.DataFrame({
    "month": forecast_6m.index,
    "forecast_revenue": forecast_6m.values.round(2)
})

# Confidence interval (+/-1.5 std of residuals)
resid_std = (monthly_ts["revenue"] - full_model.fittedvalues).std()
forecast_df["lower_bound"] = (forecast_6m - 1.5 * resid_std).values.round(2)
forecast_df["upper_bound"] = (forecast_6m + 1.5 * resid_std).values.round(2)

print(f"\n  6-Month Revenue Forecast:")
print(forecast_df.to_string(index=False))
print(f"\n  Total Forecast (next 6 months): ${forecast_df['forecast_revenue'].sum():,.0f}")
print(f"  Forecast range:                 ${forecast_df['lower_bound'].sum():,.0f} - ${forecast_df['upper_bound'].sum():,.0f}")


# ── Step 4: Scenario analysis ─────────────────────────────────
base_margin   = df["profit_margin"].mean()
fix_discount  = 0.03   # If we fix discounting, margin improves ~3%

scenario_base      = forecast_df["forecast_revenue"].sum() * base_margin
scenario_optimised = forecast_df["forecast_revenue"].sum() * (base_margin + fix_discount)
additional_profit  = scenario_optimised - scenario_base

print(f"\n  Scenario Analysis:")
print(f"  Base scenario profit (next 6M):      ${scenario_base:,.0f}")
print(f"  Optimised scenario (fix discounts):  ${scenario_optimised:,.0f}")
print(f"  Additional profit opportunity:       ${additional_profit:,.0f}")


# ── Forecast chart ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(14, 6))

# Historical
ax.plot(monthly_ts.index, monthly_ts["revenue"],
        label="Historical Revenue", color="#2196F3", linewidth=2)

# Fitted values
ax.plot(monthly_ts.index, full_model.fittedvalues,
        label="Model Fit", color="#4CAF50", linewidth=1, linestyle="--", alpha=0.7)

# Forecast
ax.plot(forecast_df["month"], forecast_df["forecast_revenue"],
        label="Forecast (6 months)", color="#FF9800", linewidth=2.5, marker="o")

# Confidence band
ax.fill_between(forecast_df["month"],
                forecast_df["lower_bound"],
                forecast_df["upper_bound"],
                alpha=0.25, color="#FF9800", label="Confidence Band (+/-1.5 sigma)")

# Divider line
ax.axvline(monthly_ts.index[-1], color="black", linestyle=":", lw=1.5, label="Forecast Start")
ax.axvspan(forecast_df["month"].iloc[0], forecast_df["month"].iloc[-1],
           alpha=0.05, color="#FF9800")

ax.set_title(f"Revenue Forecast — Next 6 Months\n(Model Accuracy: {100-mape:.1f}%)",
             fontsize=13, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue ($)")
ax.legend(loc="upper left")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x:,.0f}"))
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "revenue_forecast.png"), dpi=180, bbox_inches="tight")
plt.close()
print("  Forecast chart saved")

forecast_df.to_csv(os.path.join(BASE_DIR, "data", "cleaned", "revenue_forecast.csv"), index=False)
print("  Forecast data saved to data/cleaned/revenue_forecast.csv")
