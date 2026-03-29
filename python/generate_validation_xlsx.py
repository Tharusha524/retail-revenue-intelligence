"""
generate_validation_xlsx.py — Create Excel validation workbook
Outputs: excel/initial_validation.xlsx
Run AFTER 01_data_cleaning.py has produced orders_clean.csv
"""

import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCEL_DIR = os.path.join(BASE_DIR, "excel")
os.makedirs(EXCEL_DIR, exist_ok=True)

# Load cleaned data
df = pd.read_csv(os.path.join(BASE_DIR, "data", "cleaned", "orders_clean.csv"),
                 parse_dates=["order_date"])

wb = Workbook()

# ── Styling ──────────────────────────────────────────────
header_font = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
good_fill   = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
bad_fill    = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
thin_border = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin")
)

def style_header(ws, row=1, max_col=4):
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")
        cell.border = thin_border

# ══════════════════════════════════════════════════════════
# Sheet 1: DATA QUALITY LOG
# ══════════════════════════════════════════════════════════
ws1 = wb.active
ws1.title = "DATA QUALITY LOG"

headers = ["Check", "Expected", "Actual", "Action Required"]
for col, h in enumerate(headers, 1):
    ws1.cell(row=1, column=col, value=h)
style_header(ws1, 1, 4)

# Build quality checks
checks = [
    ("Row count", "~10,000", f"{len(df):,}", "None" if len(df) > 5000 else "INVESTIGATE"),
    ("Null values (sales)", "0", str(df["sales"].isna().sum()), "None" if df["sales"].isna().sum() == 0 else "FIX"),
    ("Negative sales", "0", str((df["sales"] <= 0).sum()), "None" if (df["sales"] > 0).all() else "INVESTIGATE"),
    ("Date range", "2014-2017",
     f"{df['order_date'].min().year}-{df['order_date'].max().year}", "None"),
    ("Duplicate order IDs", "Expected (multi-item)", str(df["order_id"].duplicated().sum()), "Multi-item orders"),
    ("Discount range", "0.0 - 1.0",
     f"{df['discount'].min():.2f} - {df['discount'].max():.2f}",
     "None" if df["discount"].between(0, 1).all() else "FIX"),
    ("Category values", "3 distinct", str(df["category"].nunique()), "None"),
    ("Sub-category values", "17 distinct", str(df["sub_category"].nunique()), "None"),
    ("Unique customers", ">500", str(df["customer_id"].nunique()), "None"),
    ("Sales outliers (|z|>3)", "Few", str(df["is_outlier"].sum()), "Flagged, not removed"),
    ("Loss-making orders", "Expected", f"{(~df['is_profitable']).sum():,} ({(~df['is_profitable']).mean()*100:.1f}%)", "Root cause investigation"),
    ("Return rate", "<20%", f"{df['returned'].mean()*100:.1f}%", "None" if df["returned"].mean() < 0.2 else "INVESTIGATE"),
]

for row, (check, expected, actual, action) in enumerate(checks, 2):
    ws1.cell(row=row, column=1, value=check).border = thin_border
    ws1.cell(row=row, column=2, value=expected).border = thin_border
    ws1.cell(row=row, column=3, value=actual).border = thin_border
    cell = ws1.cell(row=row, column=4, value=action)
    cell.border = thin_border
    if "FIX" in action or "INVESTIGATE" in action:
        cell.fill = bad_fill
    elif action == "None":
        cell.fill = good_fill

for col in [1, 2, 3, 4]:
    ws1.column_dimensions[chr(64 + col)].width = 25


# ══════════════════════════════════════════════════════════
# Sheet 2: PIVOT — Category x Year (Sales & Profit)
# ══════════════════════════════════════════════════════════
ws2 = wb.create_sheet("Category x Year Pivot")

pivot_sales = df.pivot_table(values="sales", index="category",
                             columns="year", aggfunc="sum").round(2)
pivot_profit = df.pivot_table(values="profit", index="category",
                              columns="year", aggfunc="sum").round(2)

ws2.cell(row=1, column=1, value="SALES BY CATEGORY & YEAR").font = Font(bold=True, size=12)
row_offset = 3
ws2.cell(row=row_offset, column=1, value="Category")
for col_idx, year in enumerate(pivot_sales.columns, 2):
    ws2.cell(row=row_offset, column=col_idx, value=year)
style_header(ws2, row_offset, len(pivot_sales.columns) + 1)

for r_idx, (cat, row_data) in enumerate(pivot_sales.iterrows(), row_offset + 1):
    ws2.cell(row=r_idx, column=1, value=cat).border = thin_border
    for c_idx, val in enumerate(row_data, 2):
        ws2.cell(row=r_idx, column=c_idx, value=round(val, 2)).border = thin_border
        ws2.cell(row=r_idx, column=c_idx).number_format = '#,##0.00'

profit_start = row_offset + len(pivot_sales) + 3
ws2.cell(row=profit_start, column=1, value="PROFIT BY CATEGORY & YEAR").font = Font(bold=True, size=12)
profit_header = profit_start + 1
ws2.cell(row=profit_header, column=1, value="Category")
for col_idx, year in enumerate(pivot_profit.columns, 2):
    ws2.cell(row=profit_header, column=col_idx, value=year)
style_header(ws2, profit_header, len(pivot_profit.columns) + 1)

for r_idx, (cat, row_data) in enumerate(pivot_profit.iterrows(), profit_header + 1):
    ws2.cell(row=r_idx, column=1, value=cat).border = thin_border
    for c_idx, val in enumerate(row_data, 2):
        cell = ws2.cell(row=r_idx, column=c_idx, value=round(val, 2))
        cell.border = thin_border
        cell.number_format = '#,##0.00'
        if val < 0:
            cell.fill = bad_fill

ws2.column_dimensions["A"].width = 20
for c in range(2, 7):
    ws2.column_dimensions[chr(64 + c)].width = 15


# ══════════════════════════════════════════════════════════
# Sheet 3: Return Rate by Category
# ══════════════════════════════════════════════════════════
ws3 = wb.create_sheet("Return Rate by Category")

return_data = df.groupby("category").agg(
    total_orders=("order_id", "count"),
    returned_orders=("returned", "sum"),
    returned_revenue=("sales", lambda x: x[df.loc[x.index, "returned"] == 1].sum()),
).reset_index()
return_data["return_rate_%"] = (return_data["returned_orders"] / return_data["total_orders"] * 100).round(2)

ws3.cell(row=1, column=1, value="RETURN RATE ANALYSIS BY CATEGORY").font = Font(bold=True, size=12)
headers3 = ["Category", "Total Orders", "Returned Orders", "Return Rate %", "Returned Revenue"]
for col, h in enumerate(headers3, 1):
    ws3.cell(row=3, column=col, value=h)
style_header(ws3, 3, 5)

for r_idx, row_data in return_data.iterrows():
    ws3.cell(row=r_idx + 4, column=1, value=row_data["category"]).border = thin_border
    ws3.cell(row=r_idx + 4, column=2, value=int(row_data["total_orders"])).border = thin_border
    ws3.cell(row=r_idx + 4, column=3, value=int(row_data["returned_orders"])).border = thin_border
    ws3.cell(row=r_idx + 4, column=4, value=row_data["return_rate_%"]).border = thin_border
    ws3.cell(row=r_idx + 4, column=5, value=round(row_data["returned_revenue"], 2)).border = thin_border
    ws3.cell(row=r_idx + 4, column=5).number_format = '#,##0.00'

for c in range(1, 6):
    ws3.column_dimensions[chr(64 + c)].width = 20


# ══════════════════════════════════════════════════════════
# Sheet 4: Monthly Revenue Trend
# ══════════════════════════════════════════════════════════
ws4 = wb.create_sheet("Monthly Revenue Trend")

monthly = df.groupby(df["order_date"].dt.to_period("M")).agg(
    revenue=("sales", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "count")
).reset_index()
monthly["order_date"] = monthly["order_date"].astype(str)
monthly["margin_%"] = (monthly["profit"] / monthly["revenue"] * 100).round(2)

ws4.cell(row=1, column=1, value="MONTHLY REVENUE TREND").font = Font(bold=True, size=12)
headers4 = ["Month", "Revenue", "Profit", "Orders", "Margin %"]
for col, h in enumerate(headers4, 1):
    ws4.cell(row=3, column=col, value=h)
style_header(ws4, 3, 5)

for r_idx, row_data in monthly.iterrows():
    ws4.cell(row=r_idx + 4, column=1, value=row_data["order_date"]).border = thin_border
    ws4.cell(row=r_idx + 4, column=2, value=round(row_data["revenue"], 2)).border = thin_border
    ws4.cell(row=r_idx + 4, column=2).number_format = '#,##0.00'
    ws4.cell(row=r_idx + 4, column=3, value=round(row_data["profit"], 2)).border = thin_border
    ws4.cell(row=r_idx + 4, column=3).number_format = '#,##0.00'
    ws4.cell(row=r_idx + 4, column=4, value=int(row_data["orders"])).border = thin_border
    ws4.cell(row=r_idx + 4, column=5, value=row_data["margin_%"]).border = thin_border

for c in range(1, 6):
    ws4.column_dimensions[chr(64 + c)].width = 18


# ── Save ──────────────────────────────────────────────────
output_path = os.path.join(EXCEL_DIR, "initial_validation.xlsx")
wb.save(output_path)
print(f"  Excel validation workbook saved: {output_path}")
