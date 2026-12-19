"""
Phase 1 — Data Ingestion & Cleaning
====================================
Loads all 6 Olist CSV files, merges them into a master DataFrame,
cleans the data, engineers features, and saves the cleaned output.

Author: Snehith Chatrathi
"""

import pandas as pd
import numpy as np
import os
import sys

# Windows defaults to cp1252 when output is piped/redirected, which cannot
# encode the symbols printed below (e.g. arrows, check marks) and would crash.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# Configuration — all paths relative to project root
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
OUTPUT_PATH = os.path.join(DATA_DIR, "cleaned_olist.csv")


def load_raw_data(data_dir):
    """
    Load all 6 raw Olist CSV files from the data directory.

    Returns a dict of DataFrames keyed by short name.
    """
    files = {
        "orders":     "olist_orders_dataset.csv",
        "items":      "olist_order_items_dataset.csv",
        "payments":   "olist_order_payments_dataset.csv",
        "customers":  "olist_customers_dataset.csv",
        "products":   "olist_products_dataset.csv",
        "sellers":    "olist_sellers_dataset.csv",
    }

    dfs = {}
    for key, filename in files.items():
        path = os.path.join(data_dir, filename)
        if not os.path.exists(path):
            print(f"ERROR: Missing file — {path}")
            sys.exit(1)
        dfs[key] = pd.read_csv(path)
        print(f"  Loaded {key:12s} → {dfs[key].shape[0]:>8,} rows × {dfs[key].shape[1]:>2} cols  |  {filename}")

    # Also load the category translation table (Portuguese → English)
    trans_path = os.path.join(data_dir, "product_category_name_translation.csv")
    if os.path.exists(trans_path):
        dfs["translation"] = pd.read_csv(trans_path)
        print(f"  Loaded {'translation':12s} → {dfs['translation'].shape[0]:>8,} rows × {dfs['translation'].shape[1]:>2} cols  |  product_category_name_translation.csv")
    else:
        dfs["translation"] = None
        print("  WARNING: product_category_name_translation.csv not found — categories will remain in Portuguese.")

    return dfs


def merge_dataframes(dfs):
    """
    Merge all DataFrames into one master table at the order-item level.

    Merge strategy (documented):
    1. Start with ORDERS as the base (one row per order)
    2. Join ORDER_ITEMS on order_id → expands to one row per item
    3. Join PRODUCTS on product_id → adds product details
    4. Join SELLERS on seller_id → adds seller location
    5. Join CUSTOMERS on customer_id → adds customer location
    6. Aggregate PAYMENTS to order level, then join on order_id
       (avoids row explosion since one order can have multiple payments)
    7. Translate product categories from Portuguese to English
    """
    print("\n── Merging DataFrames ──")

    # Step 1-2: Orders + Items
    master = dfs["orders"].merge(dfs["items"], on="order_id", how="inner")
    print(f"  Orders × Items          → {master.shape[0]:>9,} rows")

    # Step 3: + Products
    master = master.merge(dfs["products"], on="product_id", how="left")
    print(f"  + Products              → {master.shape[0]:>9,} rows")

    # Step 4: + Sellers
    master = master.merge(dfs["sellers"], on="seller_id", how="left")
    print(f"  + Sellers               → {master.shape[0]:>9,} rows")

    # Step 5: + Customers
    master = master.merge(dfs["customers"], on="customer_id", how="left")
    print(f"  + Customers             → {master.shape[0]:>9,} rows")

    # Step 6: Aggregate payments to order level before joining
    # DECISION: Aggregate payment_value to sum per order, keep the
    # primary payment_type (the one with the highest value)
    payments_agg = (
        dfs["payments"]
        .sort_values("payment_value", ascending=False)
        .groupby("order_id")
        .agg(
            payment_type=("payment_type", "first"),         # dominant payment type
            payment_installments=("payment_installments", "max"),
            payment_value=("payment_value", "sum"),         # total payment
        )
        .reset_index()
    )
    master = master.merge(payments_agg, on="order_id", how="left")
    print(f"  + Payments (aggregated) → {master.shape[0]:>9,} rows")

    # Step 7: Translate categories
    if dfs["translation"] is not None:
        master = master.merge(
            dfs["translation"],
            on="product_category_name",
            how="left",
        )
        # DECISION: Use English name where available, fall back to Portuguese
        master["product_category_name_english"] = master[
            "product_category_name_english"
        ].fillna(master["product_category_name"])
        print(f"  + Category translation  → {master.shape[0]:>9,} rows")
    else:
        master["product_category_name_english"] = master["product_category_name"]

    return master


def parse_dates(df):
    """
    Parse all date/timestamp columns to datetime dtype.

    Columns parsed:
    - order_purchase_timestamp
    - order_approved_at
    - order_delivered_carrier_date
    - order_delivered_customer_date
    - order_estimated_delivery_date
    - shipping_limit_date
    """
    date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "shipping_limit_date",
    ]
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
            print(f"  Parsed → {col}")
    return df


def clean_data(df):
    """
    Clean the master DataFrame:
    1. Drop exact duplicate rows
    2. Handle nulls with documented decisions
    3. Filter to delivered orders only
    """
    print("\n── Cleaning Data ──")
    initial_rows = len(df)

    # 1. Drop exact duplicates
    df = df.drop_duplicates()
    dups_removed = initial_rows - len(df)
    print(f"  Duplicates removed: {dups_removed:,}")

    # 2. Handle nulls — document every decision
    # DECISION: product_category_name_english — fill with 'unknown'
    #   Reason: ~1,500 items have no category; we keep them but label explicitly
    df["product_category_name_english"] = df["product_category_name_english"].fillna("unknown")

    # DECISION: product physical attributes (weight, dimensions) — fill with median
    #   Reason: needed for potential shipping analysis; median is robust to outliers
    physical_cols = [
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ]
    for col in physical_cols:
        if col in df.columns:
            median_val = df[col].median()
            null_count = df[col].isnull().sum()
            df[col] = df[col].fillna(median_val)
            print(f"  {col}: filled {null_count:,} nulls with median ({median_val:.1f})")

    # DECISION: order_approved_at — drop rows where approval date is null
    #   Reason: only ~0.15% of rows; these are likely cancelled before approval
    if "order_approved_at" in df.columns:
        null_approved = df["order_approved_at"].isnull().sum()
        df = df.dropna(subset=["order_approved_at"])
        print(f"  order_approved_at: dropped {null_approved:,} rows with null approval date")

    # DECISION: payment_type — fill with 'unknown'
    if "payment_type" in df.columns:
        null_pay = df["payment_type"].isnull().sum()
        df["payment_type"] = df["payment_type"].fillna("unknown")
        print(f"  payment_type: filled {null_pay:,} nulls with 'unknown'")

    # 3. Filter to delivered orders only
    # INSIGHT: Only delivered orders represent completed transactions with reliable
    # delivery metrics. Other statuses (shipped, cancelled, etc.) would skew analysis.
    pre_filter = len(df)
    df = df[df["order_status"] == "delivered"].copy()
    filtered_out = pre_filter - len(df)
    print(f"  Filtered to 'delivered' only: removed {filtered_out:,} non-delivered rows")
    print(f"  Final row count: {len(df):,}")

    return df


def engineer_features(df):
    """
    Create new analytical columns:
    - order_month:   YYYY-MM string from order_purchase_timestamp
    - delivery_days: actual days between order_delivered_customer_date and order_purchase_timestamp
    - is_late:       boolean — actual delivery date > estimated delivery date
    - revenue:       price + freight_value (total customer cost per item)
    - profit_proxy:  price × 0.30 (estimated 30% margin on product price)
    """
    print("\n── Engineering Features ──")

    # order_month — for time-series aggregation
    df["order_month"] = df["order_purchase_timestamp"].dt.to_period("M").astype(str)
    print("  ✓ order_month (YYYY-MM)")

    # delivery_days — actual time from purchase to delivery
    # DECISION: Use order_delivered_customer_date - order_purchase_timestamp
    #   This captures the full customer wait time, not just shipping time
    df["delivery_days"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.days
    print("  ✓ delivery_days (purchase → delivery)")

    # is_late — was the order delivered after the estimated date?
    df["is_late"] = df["order_delivered_customer_date"] > df["order_estimated_delivery_date"]
    late_pct = df["is_late"].mean() * 100
    # INSIGHT: Late delivery rate across all orders — a key logistics KPI
    print(f"  ✓ is_late (overall late rate: {late_pct:.1f}%)")

    # revenue — total amount the customer paid for this item
    df["revenue"] = df["price"] + df["freight_value"]
    total_rev = df["revenue"].sum()
    print(f"  ✓ revenue = price + freight (total: R${total_rev:,.2f})")

    # profit_proxy — estimated margin (30% of product price)
    # DECISION: Use 30% as a reasonable proxy for marketplace take-rate
    #   Actual margins would require seller cost data not in this dataset
    df["profit_proxy"] = df["price"] * 0.30
    print(f"  ✓ profit_proxy = price × 0.30 (total: R${df['profit_proxy'].sum():,.2f})")

    return df


def print_data_quality_report(df):
    """
    Print a comprehensive data quality report covering:
    - Shape, dtypes, memory usage
    - Null counts per column
    - Date range
    - Key statistics
    """
    print("\n" + "=" * 70)
    print("              DATA QUALITY REPORT")
    print("=" * 70)

    print(f"\n  Shape:  {df.shape[0]:,} rows × {df.shape[1]} columns")
    print(f"  Memory: {df.memory_usage(deep=True).sum() / 1e6:.1f} MB")

    # Date range
    if "order_purchase_timestamp" in df.columns:
        min_date = df["order_purchase_timestamp"].min()
        max_date = df["order_purchase_timestamp"].max()
        print(f"  Date range: {min_date.strftime('%Y-%m-%d')} → {max_date.strftime('%Y-%m-%d')}")

    # Dtypes summary
    print(f"\n  Dtypes:")
    for dtype, count in df.dtypes.value_counts().items():
        print(f"    {str(dtype):20s} → {count} columns")

    # Null counts
    nulls = df.isnull().sum()
    null_cols = nulls[nulls > 0]
    if len(null_cols) > 0:
        print(f"\n  Columns with nulls ({len(null_cols)}):")
        for col, cnt in null_cols.sort_values(ascending=False).items():
            pct = cnt / len(df) * 100
            print(f"    {col:45s} → {cnt:>7,} ({pct:.2f}%)")
    else:
        print("\n  ✓ No null values remaining")

    # Key stats
    print(f"\n  Key Statistics:")
    if "revenue" in df.columns:
        print(f"    Total Revenue:        R${df['revenue'].sum():>15,.2f}")
        print(f"    Avg Revenue/Item:     R${df['revenue'].mean():>15,.2f}")
    if "delivery_days" in df.columns:
        print(f"    Avg Delivery Days:    {df['delivery_days'].mean():>15.1f}")
        print(f"    Median Delivery Days: {df['delivery_days'].median():>15.1f}")
    if "is_late" in df.columns:
        print(f"    Late Delivery Rate:   {df['is_late'].mean() * 100:>14.1f}%")
    if "customer_unique_id" in df.columns:
        print(f"    Unique Customers:     {df['customer_unique_id'].nunique():>15,}")
    if "order_id" in df.columns:
        print(f"    Unique Orders:        {df['order_id'].nunique():>15,}")
    if "product_id" in df.columns:
        print(f"    Unique Products:      {df['product_id'].nunique():>15,}")

    print("\n" + "=" * 70)


def save_cleaned_data(df, output_path):
    """
    Save the cleaned master DataFrame to CSV.
    """
    df.to_csv(output_path, index=False)
    file_size_mb = os.path.getsize(output_path) / 1e6
    print(f"\n  ✓ Saved cleaned data → {output_path}")
    print(f"    File size: {file_size_mb:.1f} MB")
    print(f"    Rows: {len(df):,}  |  Columns: {df.shape[1]}")


def main():
    """
    Main pipeline: Load → Merge → Parse → Clean → Engineer → Save → Report
    """
    print("=" * 70)
    print("  PHASE 1 — DATA INGESTION & CLEANING")
    print("=" * 70)

    # Step 1: Load raw data
    print("\n── Loading Raw Data ──")
    dfs = load_raw_data(DATA_DIR)

    # Step 2: Merge into master
    master = merge_dataframes(dfs)

    # Step 3: Parse dates
    print("\n── Parsing Date Columns ──")
    master = parse_dates(master)

    # Step 4-5: Clean (drop dupes, handle nulls, filter delivered)
    master = clean_data(master)

    # Step 6: Engineer features
    master = engineer_features(master)

    # Step 7: Save
    save_cleaned_data(master, OUTPUT_PATH)

    # Step 8: Quality report
    print_data_quality_report(master)

    # 5-row preview
    print("\n── 5-Row Preview ──")
    preview_cols = [
        "order_id", "order_month", "product_category_name_english",
        "customer_state", "revenue", "profit_proxy",
        "delivery_days", "is_late", "payment_type",
    ]
    # Only show columns that exist
    preview_cols = [c for c in preview_cols if c in master.columns]
    print(master[preview_cols].head().to_string(index=False))

    print("\n✅ Phase 1 complete!")
    return master


if __name__ == "__main__":
    main()
