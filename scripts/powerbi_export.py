"""
Phase 4 — Power BI Export
==========================
Creates a star schema from the cleaned master dataset for use in Power BI.
Generates the following tables:
- fact_order_items
- dim_customers
- dim_products
- dim_sellers
- dim_date

Author: Snehith Chatrathi
Run this script from the project root:
    python scripts/powerbi_export.py
"""

import pandas as pd
import numpy as np
import os
import sys

# Windows defaults to cp1252 when output is piped/redirected, which cannot
# encode the symbols printed below and would crash.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
INPUT_FILE = os.path.join(DATA_DIR, "cleaned_olist.csv")
OUTPUT_DIR = os.path.join(DATA_DIR, "outputs")

def export_star_schema():
    print("=" * 70)
    print("  PHASE 4 — POWER BI EXPORT (STAR SCHEMA)")
    print("=" * 70)

    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("\nLoading master dataset...")
    try:
        df = pd.read_csv(INPUT_FILE, parse_dates=[
            'order_purchase_timestamp', 'order_approved_at', 
            'order_delivered_carrier_date', 'order_delivered_customer_date', 
            'order_estimated_delivery_date'
        ])
        print(f"  Loaded {df.shape[0]:,} rows.")
    except Exception as e:
        print(f"Error loading {INPUT_FILE}: {e}")
        return

    # 1. dim_customers
    print("\nGenerating dim_customers...")
    customer_cols = ['customer_id', 'customer_unique_id', 'customer_zip_code_prefix', 'customer_city', 'customer_state']
    # Filter columns that actually exist
    customer_cols = [c for c in customer_cols if c in df.columns]
    dim_customers = df[customer_cols].drop_duplicates(subset=['customer_id'])
    cust_path = os.path.join(OUTPUT_DIR, "dim_customers.csv")
    dim_customers.to_csv(cust_path, index=False)
    print(f"  [SUCCESS] Saved {len(dim_customers):,} rows -> {cust_path}")

    # 2. dim_products
    print("Generating dim_products...")
    product_cols = ['product_id', 'product_category_name_english', 'product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm']
    product_cols = [c for c in product_cols if c in df.columns]
    dim_products = df[product_cols].drop_duplicates(subset=['product_id'])
    prod_path = os.path.join(OUTPUT_DIR, "dim_products.csv")
    dim_products.to_csv(prod_path, index=False)
    print(f"  [SUCCESS] Saved {len(dim_products):,} rows -> {prod_path}")

    # 3. dim_sellers
    print("Generating dim_sellers...")
    seller_cols = ['seller_id', 'seller_zip_code_prefix', 'seller_city', 'seller_state']
    seller_cols = [c for c in seller_cols if c in df.columns]
    dim_sellers = df[seller_cols].drop_duplicates(subset=['seller_id'])
    seller_path = os.path.join(OUTPUT_DIR, "dim_sellers.csv")
    dim_sellers.to_csv(seller_path, index=False)
    print(f"  [SUCCESS] Saved {len(dim_sellers):,} rows -> {seller_path}")

    # 4. dim_date
    print("Generating dim_date...")
    if 'order_purchase_timestamp' in df.columns:
        min_date = df['order_purchase_timestamp'].min().date()
        max_date = df['order_purchase_timestamp'].max().date()
        date_range = pd.date_range(start=min_date, end=max_date, freq='D')
        
        dim_date = pd.DataFrame({'DateKey': date_range})
        dim_date['DateKeyStr'] = dim_date['DateKey'].dt.strftime('%Y%m%d').astype(int)
        dim_date['Date'] = dim_date['DateKey'].dt.date
        dim_date['Year'] = dim_date['DateKey'].dt.year
        dim_date['Month'] = dim_date['DateKey'].dt.month
        dim_date['MonthName'] = dim_date['DateKey'].dt.strftime('%B')
        dim_date['Quarter'] = dim_date['DateKey'].dt.quarter
        dim_date['DayOfWeek'] = dim_date['DateKey'].dt.dayofweek
        dim_date['DayName'] = dim_date['DateKey'].dt.strftime('%A')
        dim_date['IsWeekend'] = dim_date['DayOfWeek'].isin([5, 6]).astype(int)
        
        date_path = os.path.join(OUTPUT_DIR, "dim_date.csv")
        dim_date.to_csv(date_path, index=False)
        print(f"  [SUCCESS] Saved {len(dim_date):,} rows -> {date_path}")
    else:
        print("  ! Cannot generate dim_date: order_purchase_timestamp not found.")

    # 5. fact_order_items
    print("Generating fact_order_items...")
    # Add a DateKeyStr to the main df for joining with dim_date in PowerBI
    if 'order_purchase_timestamp' in df.columns:
        df['DateKeyStr'] = df['order_purchase_timestamp'].dt.strftime('%Y%m%d').astype(int)
    
    # Columns to keep in the fact table
    exclude_cols = ['customer_unique_id', 'customer_zip_code_prefix', 'customer_city', 'customer_state',
                    'product_category_name', 'product_category_name_english', 'product_weight_g', 
                    'product_length_cm', 'product_height_cm', 'product_width_cm',
                    'seller_zip_code_prefix', 'seller_city', 'seller_state']
    
    fact_cols = [c for c in df.columns if c not in exclude_cols]
    fact_order_items = df[fact_cols]
    
    fact_path = os.path.join(OUTPUT_DIR, "fact_orders.csv")
    fact_order_items.to_csv(fact_path, index=False)
    print(f"  [SUCCESS] Saved {len(fact_order_items):,} rows -> {fact_path}")

    print("\n✅ Power BI Export Complete!")
    print(f"All star schema tables have been saved to: {OUTPUT_DIR}")

if __name__ == "__main__":
    export_star_schema()
