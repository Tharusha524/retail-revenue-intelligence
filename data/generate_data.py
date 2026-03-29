"""
Generate realistic Superstore-like datasets for Retail Revenue Intelligence project.
Produces:
  - data/raw/superstore_sales.csv   (~9,900 orders, 2014-2017)
  - data/raw/superstore_returns.csv (returned order IDs)
  - data/external/us_cpi_quarterly.csv
"""

import pandas as pd
import numpy as np
import os
import random

np.random.seed(42)
random.seed(42)

# ── Directories ─────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
EXT_DIR = os.path.join(BASE_DIR, "data", "external")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "cleaned")

for d in [RAW_DIR, EXT_DIR, CLEAN_DIR]:
    os.makedirs(d, exist_ok=True)

print("=" * 55)
print("GENERATING SUPERSTORE-LIKE DATASETS")
print("=" * 55)

# ── Reference data ───────────────────────────────────────────
CATEGORIES = {
    "Furniture": {
        "sub_categories": ["Bookcases", "Chairs", "Furnishings", "Tables"],
        "price_range": (50, 2000),
        "base_margin": 0.05,
    },
    "Office Supplies": {
        "sub_categories": [
            "Appliances", "Art", "Binders", "Envelopes", "Fasteners",
            "Labels", "Paper", "Storage", "Supplies"
        ],
        "price_range": (5, 500),
        "base_margin": 0.18,
    },
    "Technology": {
        "sub_categories": ["Accessories", "Copiers", "Machines", "Phones"],
        "price_range": (30, 3000),
        "base_margin": 0.15,
    }
}

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
REGIONS = ["East", "West", "Central", "South"]
SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]
SHIP_DAYS = {"Standard Class": (4, 8), "Second Class": (3, 5),
             "First Class": (1, 3), "Same Day": (0, 0)}

STATES_BY_REGION = {
    "East": ["New York", "Pennsylvania", "Massachusetts", "New Jersey",
             "Connecticut", "Virginia", "Maryland", "North Carolina"],
    "West": ["California", "Washington", "Oregon", "Colorado",
             "Arizona", "Nevada", "Utah", "New Mexico"],
    "Central": ["Texas", "Illinois", "Ohio", "Michigan",
                "Minnesota", "Wisconsin", "Indiana", "Iowa"],
    "South": ["Florida", "Georgia", "Tennessee", "Kentucky",
              "Alabama", "Louisiana", "Mississippi", "South Carolina"]
}

CITIES = {
    "New York": ["New York City", "Buffalo", "Rochester"],
    "California": ["Los Angeles", "San Francisco", "San Diego", "Sacramento"],
    "Texas": ["Houston", "Dallas", "Austin", "San Antonio"],
    "Florida": ["Miami", "Orlando", "Tampa", "Jacksonville"],
    "Illinois": ["Chicago", "Springfield", "Naperville"],
    "Pennsylvania": ["Philadelphia", "Pittsburgh", "Allentown"],
    "Washington": ["Seattle", "Tacoma", "Spokane"],
    "Ohio": ["Columbus", "Cleveland", "Cincinnati"],
    "Georgia": ["Atlanta", "Savannah", "Augusta"],
    "Massachusetts": ["Boston", "Worcester", "Springfield"],
}

# ── Product name templates ────────────────────────────────────
PRODUCT_TEMPLATES = {
    "Bookcases": ["Bush {adj} Bookcase", "Sauder {adj} Library", "O'Sullivan {adj} Bookshelf"],
    "Chairs": ["Hon {adj} Chair", "Global {adj} Chair", "Office Star {adj} Chair", "Bretford {adj} Chair"],
    "Furnishings": ["Eldon {adj} Shelf", "Tenex {adj} Mat", "DAX {adj} Frame"],
    "Tables": ["Bretford {adj} Table", "Chromcraft {adj} Table", "KI {adj} Table"],
    "Appliances": ["Hamilton Beach {adj} Toaster", "Hoover {adj} Cleaner", "Belkin {adj} Surge Protector"],
    "Art": ["Newell {adj} Markers", "Avery {adj} Labels", "Prang {adj} Pencils"],
    "Binders": ["Wilson Jones {adj} Binder", "Avery {adj} Binder", "Cardinal {adj} Binder"],
    "Envelopes": ["Staple {adj} Envelopes", "Globe {adj} Envelopes"],
    "Fasteners": ["Staple Remover {adj}", "OIC {adj} Binder Clips"],
    "Labels": ["Avery {adj} Labels", "Self-Adhesive {adj} Labels"],
    "Paper": ["Xerox {adj} Paper", "Southworth {adj} Paper", "HP {adj} Paper"],
    "Storage": ["Fellowes {adj} Box", "Akro {adj} Stackable Bin", "Tenex {adj} Storage"],
    "Supplies": ["Fiskars {adj} Scissors", "Acme {adj} Stapler", "Swingline {adj} Stapler"],
    "Accessories": ["Logitech {adj} Mouse", "Belkin {adj} USB Hub", "Kensington {adj} Lock"],
    "Copiers": ["Canon {adj} Copier", "HP {adj} Copier", "Brother {adj} Fax Machine"],
    "Machines": ["Fellowes {adj} Shredder", "Cubify {adj} 3D Printer", "Lexmark {adj} Printer"],
    "Phones": ["Cisco {adj} Phone", "Polycom {adj} Phone", "AT&T {adj} Phone", "Panasonic {adj} Phone"],
}

ADJECTIVES = ["Executive", "Premium", "Classic", "Elite", "Professional",
              "Standard", "Deluxe", "Advanced", "Essential", "Ultra"]

# ── Generate customers ─────────────────────────────────────
FIRST_NAMES = ["Sean", "Tamara", "Rick", "Erin", "Pete",
               "Maria", "Ken", "Brett", "Karen", "Tracy",
               "Alan", "Claire", "Bill", "Agnes", "Luke",
               "Janet", "Todd", "Monica", "Harold", "Becky",
               "Carlos", "Priya", "Wei", "Olga", "Yuki",
               "Andre", "Fatima", "Raj", "Sonia", "Marco"]
LAST_NAMES = ["O'Donnell", "Hawkins", "Erickson", "Smith", "Jones",
              "Williams", "Brown", "Davis", "Miller", "Wilson",
              "Anderson", "Taylor", "Thomas", "Jackson", "White",
              "Harris", "Martin", "Garcia", "Martinez", "Robinson",
              "Clark", "Lewis", "Lee", "Walker", "Hall",
              "Allen", "Young", "Hernandez", "King", "Wright"]

num_customers = 793
customers = []
for i in range(num_customers):
    region = random.choice(REGIONS)
    state = random.choice(STATES_BY_REGION[region])
    city_choices = CITIES.get(state, [state + " City"])
    city = random.choice(city_choices)
    segment = random.choices(SEGMENTS, weights=[0.52, 0.30, 0.18])[0]

    customers.append({
        "Customer ID": f"CG-{10000 + i}",
        "Customer Name": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
        "Segment": segment,
        "Country": "United States",
        "City": city,
        "State": state,
        "Postal Code": random.randint(10000, 99999),
        "Region": region,
    })

customers_df = pd.DataFrame(customers)

# ── Generate products ──────────────────────────────────────
products = []
prod_id = 0
for cat, info in CATEGORIES.items():
    for subcat in info["sub_categories"]:
        templates = PRODUCT_TEMPLATES[subcat]
        for tmpl in templates:
            for adj in random.sample(ADJECTIVES, min(3, len(ADJECTIVES))):
                name = tmpl.replace("{adj}", adj)
                low, high = info["price_range"]
                base_price = round(random.uniform(low, high), 2)
                products.append({
                    "Product ID": f"FUR-{cat[:2].upper()}-{prod_id:05d}" if cat == "Furniture"
                                  else f"OFF-{subcat[:2].upper()}-{prod_id:05d}" if cat == "Office Supplies"
                                  else f"TEC-{subcat[:2].upper()}-{prod_id:05d}",
                    "Category": cat,
                    "Sub-Category": subcat,
                    "Product Name": name,
                    "Base Price": base_price,
                })
                prod_id += 1

products_df = pd.DataFrame(products)
print(f"  Generated {len(products_df)} unique products")

# ── Generate orders ────────────────────────────────────────
# Seasonal weights: Q4 gets massive spike to mimic retail seasonality
MONTHLY_WEIGHTS = [0.06, 0.06, 0.07, 0.07, 0.07, 0.08,
                   0.08, 0.08, 0.09, 0.08, 0.11, 0.15]

# Year-over-year revenue growth (but profit declines in later years due to discounting)
YEAR_ORDER_COUNTS = {2014: 1900, 2015: 2200, 2016: 2500, 2017: 3300}

# Loss-making sub-categories (intentionally set)
LOSS_MAKERS = {"Tables": -0.08, "Bookcases": -0.03, "Supplies": -0.01}

all_orders = []
row_id = 1

for year, n_orders in YEAR_ORDER_COUNTS.items():
    for _ in range(n_orders):
        # Pick month based on seasonal weights
        month = random.choices(range(1, 13), weights=MONTHLY_WEIGHTS)[0]
        day = random.randint(1, 28)
        order_date = pd.Timestamp(year=year, month=month, day=day)

        # Pick customer, product
        cust = customers_df.sample(1).iloc[0]
        prod = products_df.sample(1).iloc[0]

        # Ship mode and date
        ship_mode = random.choices(
            SHIP_MODES, weights=[0.60, 0.20, 0.15, 0.05]
        )[0]
        ship_min, ship_max = SHIP_DAYS[ship_mode]
        ship_days = random.randint(ship_min, ship_max)
        ship_date = order_date + pd.Timedelta(days=ship_days)

        # Quantity
        quantity = random.choices(
            [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14],
            weights=[0.25, 0.20, 0.18, 0.12, 0.08, 0.05, 0.03, 0.03, 0.02, 0.01, 0.01, 0.01, 0.01]
        )[0]

        # Sales (base_price * quantity with some noise)
        base = prod["Base Price"]
        sales = round(base * quantity * random.uniform(0.8, 1.2), 2)

        # Discount — more aggressive in 2016-2017 (this is the root cause!)
        if year <= 2015:
            discount = random.choices(
                [0.0, 0.05, 0.10, 0.15, 0.20],
                weights=[0.50, 0.15, 0.15, 0.12, 0.08]
            )[0]
        else:
            # More aggressive discounting in later years
            discount = random.choices(
                [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50],
                weights=[0.30, 0.10, 0.12, 0.10, 0.12, 0.08, 0.06, 0.05, 0.04, 0.02, 0.01]
            )[0]

        # Profit calculation — strongly influenced by discount and sub-category
        cat = prod["Category"]
        subcat = prod["Sub-Category"]
        cat_base_margin = CATEGORIES[cat]["base_margin"]

        if subcat in LOSS_MAKERS:
            effective_margin = LOSS_MAKERS[subcat]
        else:
            effective_margin = cat_base_margin

        # Discount impact on margin (discount destroys profit non-linearly)
        if discount > 0.20:
            margin = effective_margin - (discount * 1.8) + random.uniform(-0.05, 0.02)
        elif discount > 0:
            margin = effective_margin - (discount * 0.6) + random.uniform(-0.03, 0.03)
        else:
            margin = effective_margin + random.uniform(0.05, 0.20)

        profit = round(sales * margin, 2)

        # Order ID (some orders have multiple items — same order_id)
        order_id = f"CA-{year}-{random.randint(100000, 999999)}"

        all_orders.append({
            "Row ID": row_id,
            "Order ID": order_id,
            "Order Date": order_date.strftime("%d/%m/%Y"),
            "Ship Date": ship_date.strftime("%d/%m/%Y"),
            "Ship Mode": ship_mode,
            "Customer ID": cust["Customer ID"],
            "Customer Name": cust["Customer Name"],
            "Segment": cust["Segment"],
            "Country": cust["Country"],
            "City": cust["City"],
            "State": cust["State"],
            "Postal Code": cust["Postal Code"],
            "Region": cust["Region"],
            "Product ID": prod["Product ID"],
            "Category": cat,
            "Sub-Category": subcat,
            "Product Name": prod["Product Name"],
            "Sales": sales,
            "Quantity": quantity,
            "Discount": discount,
            "Profit": profit,
        })
        row_id += 1

orders_df = pd.DataFrame(all_orders)
print(f"  Generated {len(orders_df):,} orders")
print(f"  Date range: {orders_df['Order Date'].iloc[0]} → {orders_df['Order Date'].iloc[-1]}")
print(f"  Total sales: ${orders_df['Sales'].sum():,.2f}")
print(f"  Total profit: ${orders_df['Profit'].sum():,.2f}")

# ── Verify built-in patterns ──────────────────────────────
orders_df_temp = orders_df.copy()
orders_df_temp["_date"] = pd.to_datetime(orders_df_temp["Order Date"], dayfirst=True)
orders_df_temp["_year"] = orders_df_temp["_date"].dt.year
yr_summary = orders_df_temp.groupby("_year").agg(
    revenue=("Sales", "sum"), profit=("Profit", "sum")
).round(0)
yr_summary["margin"] = (yr_summary["profit"] / yr_summary["revenue"] * 100).round(1)
print("\n  Year-over-year summary:")
print(yr_summary.to_string())

# ── Save sales CSV ─────────────────────────────────────────
sales_path = os.path.join(RAW_DIR, "superstore_sales.csv")
orders_df.to_csv(sales_path, index=False)
print(f"\n  ✅ Saved: {sales_path}")

# ── Generate returns ───────────────────────────────────────
# Higher return rate for Furniture, especially Tables
return_candidates = orders_df.copy()
return_candidates["_cat"] = orders_df["Category"]
return_candidates["_sub"] = orders_df["Sub-Category"]

return_probs = return_candidates.apply(
    lambda r: 0.12 if r["_sub"] in ["Tables", "Bookcases", "Machines"]
              else 0.08 if r["_cat"] == "Furniture"
              else 0.04, axis=1
)
return_mask = np.random.random(len(return_candidates)) < return_probs
returned_orders = return_candidates[return_mask][["Order ID"]].drop_duplicates()
returned_orders["Returned"] = "Yes"

returns_path = os.path.join(RAW_DIR, "superstore_returns.csv")
returned_orders.to_csv(returns_path, index=False)
print(f"  ✅ Saved: {returns_path}  ({len(returned_orders)} returned orders)")

# ── Generate CPI data ─────────────────────────────────────
cpi_data = []
base_cpi = 236.0
for year in range(2014, 2018):
    for q in range(1, 5):
        month = (q - 1) * 3 + 1
        cpi = base_cpi + (year - 2014) * 4.5 + (q - 1) * 1.1 + random.uniform(-0.5, 0.5)
        cpi_data.append({
            "DATE": f"{year}-{month:02d}-01",
            "CPIAUCSL": round(cpi, 3)
        })

cpi_df = pd.DataFrame(cpi_data)
cpi_path = os.path.join(EXT_DIR, "us_cpi_quarterly.csv")
cpi_df.to_csv(cpi_path, index=False)
print(f"  ✅ Saved: {cpi_path}")

print("\n" + "=" * 55)
print("DATA GENERATION COMPLETE")
print("=" * 55)
