import pandas as pd
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_FILE = os.path.join(PROJECT_ROOT, 'data', 'cleaned_olist.csv')
OUTPUT_FILE = os.path.join(PROJECT_ROOT, 'data', 'outputs', 'monthly_cohort_retention.csv')

def get_month(x):
    return pd.Timestamp(x.year, x.month, 1)

def get_date_int(df, column):
    year = df[column].dt.year
    month = df[column].dt.month
    return year, month

print("Loading data...")
df = pd.read_csv(INPUT_FILE, parse_dates=['order_purchase_timestamp'])

# Get invoice month
df['InvoiceMonth'] = df['order_purchase_timestamp'].apply(get_month)

# Group by customer to find their first purchase month (CohortMonth)
grouping = df.groupby('customer_unique_id')['InvoiceMonth']
df['CohortMonth'] = grouping.transform('min')

# Calculate time offset in months
invoice_year, invoice_month = get_date_int(df, 'InvoiceMonth')
cohort_year, cohort_month = get_date_int(df, 'CohortMonth')
years_diff = invoice_year - cohort_year
months_diff = invoice_month - cohort_month
df['CohortIndex'] = years_diff * 12 + months_diff

# Count unique customers per cohort and index
cohort_data = df.groupby(['CohortMonth', 'CohortIndex'])['customer_unique_id'].nunique().reset_index()
cohort_counts = cohort_data.pivot(index='CohortMonth', columns='CohortIndex', values='customer_unique_id')

# Filter for 2017 to avoid sparse data
cohort_counts = cohort_counts[cohort_counts.index >= pd.Timestamp('2017-01-01')]
cohort_counts.index = cohort_counts.index.strftime('%Y-%m')

# Calculate retention rate
cohort_sizes = cohort_counts.iloc[:,0]
retention = cohort_counts.divide(cohort_sizes, axis=0)

# Unpivot to create a flat table for PowerBI
retention = retention.reset_index()
retention_melted = pd.melt(retention, id_vars=['CohortMonth'], var_name='months_since_first_order', value_name='retention_rate')
retention_melted = retention_melted.dropna()

# Rename columns to match expected PowerBI format
retention_melted.rename(columns={'CohortMonth': 'cohort_month'}, inplace=True)

print("Saving cohort retention...")
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
retention_melted.to_csv(OUTPUT_FILE, index=False)
print(f"[SUCCESS] Saved to {OUTPUT_FILE}")
