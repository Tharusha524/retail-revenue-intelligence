# Power BI Dashboard — Build Guide

## 📊 6-Page Executive Dashboard

This guide walks you through building the complete Power BI dashboard for the Retail Revenue Intelligence project.

---

## Data Setup

### Load Data
1. Open Power BI Desktop
2. **Get Data → Text/CSV** → Load `data/cleaned/orders_clean.csv`
3. **Get Data → Text/CSV** → Load `data/cleaned/rfm_segments.csv`
4. **Get Data → Text/CSV** → Load `data/cleaned/revenue_forecast.csv`

### Data Types (Power Query)
Ensure these columns have correct types:
- `order_date`, `ship_date` → **Date**
- `sales`, `profit`, `discount`, `profit_margin` → **Decimal Number**
- `quantity`, `returned`, `year`, `month`, `quarter` → **Whole Number**
- All text columns → **Text**

### Create Date Table
```dax
DateTable = 
ADDCOLUMNS(
    CALENDAR(DATE(2014,1,1), DATE(2018,6,30)),
    "Year", YEAR([Date]),
    "Month", MONTH([Date]),
    "Quarter", "Q" & QUARTER([Date]),
    "MonthName", FORMAT([Date], "MMM"),
    "YearMonth", FORMAT([Date], "YYYY-MM")
)
```

---

## Key DAX Measures

```dax
/* ── Core Metrics ── */
Total Revenue  = SUM(orders_clean[sales])
Total Profit   = SUM(orders_clean[profit])
Profit Margin% = DIVIDE([Total Profit], [Total Revenue]) * 100
Total Orders   = DISTINCTCOUNT(orders_clean[order_id])
Avg Order Value = DIVIDE([Total Revenue], [Total Orders])

/* ── YoY Growth ── */
Revenue LY = CALCULATE([Total Revenue], DATEADD(DateTable[Date], -1, YEAR))
YoY Growth % = DIVIDE([Total Revenue] - [Revenue LY], [Revenue LY]) * 100

/* ── Rolling 3-Month Average ── */
Revenue 3M Avg = AVERAGEX(
    DATESINPERIOD(DateTable[Date], LASTDATE(DateTable[Date]), -3, MONTH),
    [Total Revenue]
)

/* ── Return Rate ── */
Return Rate % = DIVIDE(
    CALCULATE(COUNTROWS(orders_clean), orders_clean[returned] = 1),
    COUNTROWS(orders_clean)
) * 100

/* ── Profit Destroyed by Discounting ── */
Profit Destroyed =
VAR avg_margin_no_disc = CALCULATE([Profit Margin%], orders_clean[discount] = 0) / 100
VAR high_disc_revenue = CALCULATE([Total Revenue], orders_clean[discount] > 0.20)
VAR actual_high_disc_profit = CALCULATE([Total Profit], orders_clean[discount] > 0.20)
RETURN (high_disc_revenue * avg_margin_no_disc) - actual_high_disc_profit

/* ── At-Risk Customers ── */
At Risk Count = COUNTROWS(
    FILTER(rfm_segments, rfm_segments[rfm_segment] IN {"At Risk", "Dormant"})
)

At Risk Revenue = CALCULATE(
    SUM(rfm_segments[total_revenue]),
    rfm_segments[rfm_segment] IN {"At Risk", "Dormant"}
)
```

---

## Page Layout

### Page 1 — Executive Command Centre
| Visual | Type | Fields |
|--------|------|--------|
| Revenue KPI | Card | `[Total Revenue]` |
| Profit KPI | Card | `[Total Profit]` |
| Margin KPI | Card | `[Profit Margin%]` |
| YoY Growth KPI | Card | `[YoY Growth %]` |
| Monthly Trend | Line Chart | Axis: `DateTable[YearMonth]`, Values: `[Total Revenue]`, `[Revenue 3M Avg]` |
| Category Waterfall | Waterfall Chart | Category: `orders_clean[category]`, Values: `[Total Profit]` |
| **Slicers** | Slicer | `DateTable[Year]`, `orders_clean[region]`, `orders_clean[segment]` |

### Page 2 — Root Cause Analysis
| Visual | Type | Fields |
|--------|------|--------|
| Sub-Cat Profit | Bar Chart | Axis: `sub_category`, Values: `[Total Profit]` — conditional formatting red/green |
| Discount Scatter | Scatter | X: `discount`, Y: `profit_margin`, Details: `order_id` |
| Discount Matrix | Matrix | Rows: `category`, Columns: `discount_band`, Values: `[Profit Margin%]` |
| Profit Destroyed KPI | Card | `[Profit Destroyed]` |

### Page 3 — Customer Intelligence
| Visual | Type | Fields |
|--------|------|--------|
| RFM Segments | Donut | Legend: `rfm_segment`, Values: Count of `customer_id` |
| LTV by Segment | Bar Chart | Axis: `rfm_segment`, Values: Average of `total_revenue` |
| At-Risk Table | Table | `customer_id`, `last_order`, `total_revenue`, `days_inactive` — filter `rfm_segment` = "At Risk" |
| Recency vs Revenue | Scatter | X: `days_inactive`, Y: `total_revenue` |

### Page 4 — Cohort Retention Heatmap
| Visual | Type | Fields |
|--------|------|--------|
| Retention Matrix | Matrix | Rows: `cohort_month`, Columns: `cohort_index`, Values: retention % — use conditional formatting green→red |

> **Tip**: Create a separate cohort table from `04_cohort_analysis.py` output for this page.

### Page 5 — Revenue Forecast
| Visual | Type | Fields |
|--------|------|--------|
| Forecast Line | Line Chart | Axis: `month`, Values: `forecast_revenue`, `lower_bound`, `upper_bound` from `revenue_forecast.csv` |
| Forecast Table | Table | All columns from `revenue_forecast.csv` |
| Total Forecast KPI | Card | Sum of `forecast_revenue` |

### Page 6 — Business Case
| Visual | Type | Fields |
|--------|------|--------|
| Uplift by Action | Bar Chart | Axis: Action names, Values: Uplift amounts |
| Profit Waterfall | Waterfall | Current → Action 1 → Action 2 → Action 3 → Optimised |
| Action Summary | Table | Action, Uplift, Effort, ROI |
| Total Recovery KPI | Card | Total recovery opportunity |

> **Tip**: For Pages 5 and 6, create a manual entry table or use the CSV outputs from the Python scripts.

---

## Formatting Tips
- **Theme**: Use a dark professional theme (Dark Gray + Blue accents)
- **Font**: Segoe UI throughout
- **Cards**: Use callout values with data labels
- **Conditional Formatting**: Red for negative profit, green for positive
- **Bookmarks**: Create "Base Scenario" and "Optimised Scenario" bookmarks for Page 5
