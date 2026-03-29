# 📊 Retail Revenue Intelligence

**Professional Data Analyst Project — Descriptive · Diagnostic · Predictive · Prescriptive Analytics**

### Quick Start (One-Click)
Run the entire pipeline (Data Gen -> Cleaning -> 7 Analytics Modules -> Excel) with:
```bash
python run_all.py
```

### Manual Sequence
If you prefer running modules individually:

## 🎯 Project Brief

> *"Our revenue grew 20% last year but profit dropped 8%. Something is broken in our pricing, discounting, or customer strategy. I need to know exactly what's wrong, what will happen next quarter if we do nothing, and what three actions we should take immediately."* — CFO

This project delivers **4 levels of analytics** to answer the CFO's questions:

| Level | Question | Output |
|-------|----------|--------|
| **Descriptive** | What happened? | KPI Dashboard |
| **Diagnostic** | Why did it happen? | Root Cause Analysis |
| **Predictive** | What will happen next? | Revenue Forecast |
| **Prescriptive** | What should we do? | Business Case + ROI |

## 🏛️ Architecture

```
Multiple Data Sources
  ├── superstore_sales.csv       (primary — orders & revenue)
  ├── superstore_returns.csv     (returns data — join for analysis)
  └── us_cpi_quarterly.csv       (external — CPI context)
          │
          ▼
    Excel (Quick Validation)
          │
          ▼
    Python — 7 Analytical Modules
    ├── 01_data_cleaning.py
    ├── 02_eda.py
    ├── 03_root_cause_analysis.py
    ├── 04_cohort_analysis.py
    ├── 05_regression_analysis.py
    ├── 06_forecasting.py
    └── 07_business_case.py
          │
          ▼
    PostgreSQL — Advanced SQL
    ├── Complex multi-table CTEs
    ├── Cohort retention matrix
    ├── Percentile & statistical queries
    └── Rolling window metrics
          │
          ▼
    Power BI — 6-Page Executive Dashboard
          │
          ▼
    Final Deliverable — Business Case Report
    "3 Actions That Will Recover $240K in Lost Profit"
```

## 📁 Project Structure

```
retail-revenue-intelligence/
├── data/
│   ├── raw/                          # Original datasets
│   │   ├── superstore_sales.csv
│   │   └── superstore_returns.csv
│   ├── cleaned/                      # Processed datasets
│   │   ├── orders_clean.csv
│   │   ├── returns_clean.csv
│   │   ├── rfm_segments.csv
│   │   └── revenue_forecast.csv
│   └── external/
│       └── us_cpi_quarterly.csv      # FRED CPI data
├── excel/
│   └── initial_validation.xlsx       # Data quality validation
├── sql/
│   ├── 01_schema_setup.sql
│   ├── 02_executive_kpis.sql
│   ├── 03_root_cause_queries.sql
│   ├── 04_cohort_retention.sql
│   ├── 05_advanced_segmentation.sql
│   └── 06_rolling_metrics.sql
├── python/
│   ├── 01_data_cleaning.py
│   ├── 02_eda.py
│   ├── 03_root_cause_analysis.py
│   ├── 04_cohort_analysis.py
│   ├── 05_regression_analysis.py
│   ├── 06_forecasting.py
│   ├── 07_business_case.py
│   └── charts/                       # Generated visualisations
├── dashboard/
│   └── README_powerbi.md             # Power BI build guide + DAX
├── report/
│   └── business_case_report.pdf
├── requirements.txt
└── README.md
```

## ⚙️ Setup & Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate datasets (or place your own CSVs)
python data/generate_data.py

# 3. Run the analytics pipeline
python python/01_data_cleaning.py
python python/02_eda.py
python python/03_root_cause_analysis.py
python python/04_cohort_analysis.py
python python/05_regression_analysis.py
python python/06_forecasting.py
python python/07_business_case.py

# 4. SQL (requires PostgreSQL)


psql -U analyst -d superstore_db -f sql/01_schema_setup.sql
psql -U analyst -d superstore_db -f sql/04_cohort_retention.sql
```

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| **Python** (Pandas, NumPy) | Data wrangling & analysis |
| **Scipy / Statsmodels** | Statistical testing & forecasting |
| **Scikit-learn** | Regression & feature importance |
| **Matplotlib / Seaborn** | Visualisation |
| **PostgreSQL** | Advanced SQL analytics |
| **Power BI** | Executive dashboard |
| **Excel** | Initial data validation |

## 📊 Key Findings

- **Discounting >20%** destroys profit margin (p < 0.001, statistically significant)
- **Tables & Bookcases** are structurally unprofitable sub-categories
- **~50%+ of customers** never return after first purchase
- **3 recommended actions** can recover **$240K+** in lost annual profit

## 👤 Author

Data Analyst / Analytics Consultant Portfolio Project
