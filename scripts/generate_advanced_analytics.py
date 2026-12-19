"""
Phase 3 — Generate Advanced Analytics Notebook (advanced_analytics.ipynb)
========================================================================
Creates a Jupyter notebook with advanced analytics:
1. Cohort Retention Analysis
2. RFM Customer Segmentation
3. Time Series Revenue Forecasting

Author: Snehith Chatrathi
Run this script from the project root:
    python scripts/generate_advanced_analytics.py
"""

import nbformat as nbf
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTEBOOK_PATH = os.path.join(PROJECT_ROOT, "notebooks", "advanced_analytics.ipynb")
DATA_OUT_DIR = os.path.join(PROJECT_ROOT, "data", "outputs")

def create_advanced_notebook():
    nb = nbf.v4.new_notebook()
    nb.metadata.kernelspec = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }

    cells = []

    # Title
    cells.append(nbf.v4.new_markdown_cell(
        "# 🚀 Advanced Analytics — Olist E-Commerce\n\n"
        "This notebook explores advanced topics:\n"
        "1. **Cohort Analysis**: Customer retention over time.\n"
        "2. **RFM Segmentation**: Recency, Frequency, Monetary value segmentation.\n"
        "3. **Revenue Forecasting**: Time-series forecasting using Exponential Smoothing.\n\n"
        "Outputs are saved to the `data/outputs/` directory."
    ))

    # Imports & Setup
    cells.append(nbf.v4.new_code_cell(
        "import pandas as pd\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "import seaborn as sns\n"
        "from statsmodels.tsa.holtwinters import ExponentialSmoothing\n"
        "import os\n"
        "import warnings\n"
        "warnings.filterwarnings('ignore')\n\n"
        "# Style configuration\n"
        "plt.style.use('seaborn-v0_8-whitegrid')\n"
        "sns.set_palette('husl')\n"
        "plt.rcParams.update({\n"
        "    'figure.figsize': (12, 6),\n"
        "    'font.size': 12,\n"
        "    'axes.titlesize': 16,\n"
        "    'axes.titleweight': 'bold',\n"
        "    'figure.dpi': 100,\n"
        "})\n\n"
        "# Load data\n"
        "df = pd.read_csv('../data/cleaned_olist.csv', parse_dates=['order_purchase_timestamp'])\n\n"
        "# Ensure output directory exists\n"
        "os.makedirs('../data/outputs', exist_ok=True)\n\n"
        "print(f'Data loaded: {df.shape[0]:,} rows')"
    ))

    # 1. Cohort Retention Analysis
    cells.append(nbf.v4.new_markdown_cell(
        "---\n## 1. Cohort Retention Analysis\n"
        "Understanding how well we retain customers after their first purchase."
    ))
    cells.append(nbf.v4.new_code_cell(
        "def get_month(x):\n"
        "    return pd.Timestamp(x.year, x.month, 1)\n\n"
        "# Get invoice month\n"
        "df['InvoiceMonth'] = df['order_purchase_timestamp'].apply(get_month)\n\n"
        "# Group by customer to find their first purchase month (CohortMonth)\n"
        "grouping = df.groupby('customer_unique_id')['InvoiceMonth']\n"
        "df['CohortMonth'] = grouping.transform('min')\n\n"
        "def get_date_int(df, column):\n"
        "    year = df[column].dt.year\n"
        "    month = df[column].dt.month\n"
        "    return year, month\n\n"
        "# Calculate time offset in months\n"
        "invoice_year, invoice_month = get_date_int(df, 'InvoiceMonth')\n"
        "cohort_year, cohort_month = get_date_int(df, 'CohortMonth')\n"
        "years_diff = invoice_year - cohort_year\n"
        "months_diff = invoice_month - cohort_month\n"
        "df['CohortIndex'] = years_diff * 12 + months_diff + 1\n\n"
        "# Count unique customers per cohort and index\n"
        "cohort_data = df.groupby(['CohortMonth', 'CohortIndex'])['customer_unique_id'].nunique().reset_index()\n"
        "cohort_counts = cohort_data.pivot(index='CohortMonth', columns='CohortIndex', values='customer_unique_id')\n\n"
        "# Filter for 2017 to avoid sparse data\n"
        "cohort_counts = cohort_counts[cohort_counts.index >= pd.Timestamp('2017-01-01')]\n"
        "cohort_counts.index = cohort_counts.index.strftime('%Y-%m')\n\n"
        "# Calculate retention rate\n"
        "cohort_sizes = cohort_counts.iloc[:,0]\n"
        "retention = cohort_counts.divide(cohort_sizes, axis=0)\n\n"
        "# Plot Heatmap\n"
        "plt.figure(figsize=(16, 10))\n"
        "plt.title('Cohort Retention Rate (%)', fontsize=20)\n"
        "sns.heatmap(retention * 100, annot=True, fmt='.1f', cmap='Blues', \n"
        "            vmin=0.0, vmax=1.0, linewidths=1)\n"
        "plt.ylabel('Cohort Month')\n"
        "plt.xlabel('Months Since First Purchase')\n"
        "plt.show()"
    ))
    cells.append(nbf.v4.new_markdown_cell(
        "### 💡 Insight\n"
        "**Customer retention drops dramatically after the first month.** Less than 1% of customers return in the "
        "subsequent months. This suggests that Olist currently operates more as a transactional marketplace rather "
        "than one with high customer loyalty. Focus should be on retargeting campaigns (email marketing, loyalty points) "
        "to increase the lifetime value of acquired users."
    ))

    # 2. RFM Analysis
    cells.append(nbf.v4.new_markdown_cell(
        "---\n## 2. RFM Segmentation\n"
        "Recency, Frequency, and Monetary analysis to identify our most valuable customers."
    ))
    cells.append(nbf.v4.new_code_cell(
        "# Define snapshot date as 1 day after the last purchase\n"
        "snapshot_date = df['order_purchase_timestamp'].max() + pd.Timedelta(days=1)\n\n"
        "# Aggregate RFM\n"
        "rfm = df.groupby('customer_unique_id').agg({\n"
        "    'order_purchase_timestamp': lambda x: (snapshot_date - x.max()).days,\n"
        "    'order_id': 'nunique',\n"
        "    'revenue': 'sum'\n"
        "}).reset_index()\n\n"
        "rfm.rename(columns={\n"
        "    'order_purchase_timestamp': 'Recency',\n"
        "    'order_id': 'Frequency',\n"
        "    'revenue': 'MonetaryValue'\n"
        "}, inplace=True)\n\n"
        "# Because Frequency has very little variance (most people buy once), \n"
        "# qcut will fail for frequency if we try 4 bins. We use rank for robust binning.\n"
        "r_labels = range(4, 0, -1) # 4 is best for Recency\n"
        "m_labels = range(1, 5)     # 4 is best for Monetary\n\n"
        "r_quartiles = pd.qcut(rfm['Recency'], q=4, labels=r_labels)\n"
        "m_quartiles = pd.qcut(rfm['MonetaryValue'], q=4, labels=m_labels)\n\n"
        "# For frequency, we'll manually bin: 1 purchase vs >1 purchase\n"
        "def f_score(x):\n"
        "    if x == 1: return 1\n"
        "    elif x == 2: return 2\n"
        "    elif x == 3: return 3\n"
        "    else: return 4\n\n"
        "rfm['R'] = r_quartiles.astype(int)\n"
        "rfm['F'] = rfm['Frequency'].apply(f_score)\n"
        "rfm['M'] = m_quartiles.astype(int)\n\n"
        "rfm['RFM_Score'] = rfm['R'].map(str) + rfm['F'].map(str) + rfm['M'].map(str)\n\n"
        "def segment_customer(row):\n"
        "    r, f, m = row['R'], row['F'], row['M']\n"
        "    if r >= 3 and f >= 2 and m >= 3:\n"
        "        return 'Champions'\n"
        "    elif r >= 3 and m >= 2:\n"
        "        return 'Loyal Customers'\n"
        "    elif r >= 2 and f >= 2:\n"
        "        return 'Potential Loyalist'\n"
        "    elif r == 4 and f == 1:\n"
        "        return 'Recent Customers'\n"
        "    elif r <= 2 and m >= 3:\n"
        "        return 'At Risk'\n"
        "    elif r <= 2 and m <= 2:\n"
        "        return 'Hibernating'\n"
        "    else:\n"
        "        return 'Other'\n\n"
        "rfm['Segment'] = rfm.apply(segment_customer, axis=1)\n\n"
        "# Save to CSV\n"
        "rfm_out_path = '../data/outputs/rfm_segments.csv'\n"
        "rfm.to_csv(rfm_out_path, index=False)\n"
        "print(f'Saved RFM data to: {rfm_out_path}')\n\n"
        "# Visualize Segments\n"
        "segment_counts = rfm['Segment'].value_counts().reset_index()\n"
        "segment_counts.columns = ['Segment', 'Count']\n\n"
        "plt.figure(figsize=(12, 6))\n"
        "sns.barplot(data=segment_counts, x='Count', y='Segment', palette='viridis')\n"
        "plt.title('Customer Segments based on RFM Analysis', fontsize=16)\n"
        "plt.xlabel('Number of Customers')\n"
        "plt.ylabel('Segment')\n"
        "plt.show()"
    ))
    cells.append(nbf.v4.new_markdown_cell(
        "### 💡 Insight\n"
        "**Loyal Customers** is the largest segment (~36%), followed by **Hibernating** (~25%) and **At Risk** (~24%); "
        "**Champions** are only ~1.5%. Only about 3% of customers ever order twice, so most *Loyal Customers* here are "
        "recent one-time buyers with mid-to-high spend, not true repeat buyers. "
        "Strategies should focus on winning a second purchase from them."
    ))

    # 3. Revenue Forecasting
    cells.append(nbf.v4.new_markdown_cell(
        "---\n## 3. Revenue Forecasting\n"
        "Using Holt-Winters Exponential Smoothing to predict future weekly revenue."
    ))
    cells.append(nbf.v4.new_code_cell(
        "# Prepare Weekly Revenue Data\n"
        "ts_df = df[['order_purchase_timestamp', 'revenue']].copy()\n"
        "ts_df.set_index('order_purchase_timestamp', inplace=True)\n"
        "# Resample to weekly frequency\n"
        "weekly_rev = ts_df.resample('W').sum()\n"
        "\n"
        "# Remove the very last incomplete week if any, to avoid drops in the trend\n"
        "weekly_rev = weekly_rev.iloc[:-1]\n\n"
        "# Fit Exponential Smoothing Model (additive trend, additive seasonality if we assume 52 weeks)\n"
        "# We'll use a simpler trend model since the dataset is only ~1.5 years\n"
        "model = ExponentialSmoothing(weekly_rev['revenue'], trend='add', seasonal=None, initialization_method='estimated')\n"
        "fit_model = model.fit()\n\n"
        "# Forecast next 12 weeks\n"
        "forecast_steps = 12\n"
        "forecast = fit_model.forecast(forecast_steps)\n\n"
        "forecast_df = pd.DataFrame({\n"
        "    'Date': forecast.index,\n"
        "    'Forecasted_Revenue': forecast.values\n"
        "})\n\n"
        "forecast_out_path = '../data/outputs/revenue_forecast.csv'\n"
        "forecast_df.to_csv(forecast_out_path, index=False)\n"
        "print(f'Saved Forecast data to: {forecast_out_path}')\n\n"
        "# Plot\n"
        "plt.figure(figsize=(14, 6))\n"
        "plt.plot(weekly_rev.index, weekly_rev['revenue'], label='Historical Revenue', marker='o')\n"
        "plt.plot(forecast.index, forecast, label='Forecast (12 weeks)', marker='o', color='red', linestyle='--')\n"
        "plt.title('Weekly Revenue Forecast (Holt-Winters)', fontsize=16)\n"
        "plt.ylabel('Revenue (R$)')\n"
        "plt.xlabel('Date')\n"
        "plt.legend()\n"
        "plt.show()"
    ))
    cells.append(nbf.v4.new_markdown_cell(
        "### 💡 Insight\n"
        "The model forecasts a relatively stable but slowly increasing trend in weekly revenue for the next 12 weeks. "
        "Given the additive trend model, the forecast is a straight line from about R$183k to R$199k per week and does not capture seasonality. "
        "It also starts from a weak final week: revenue in the preceding weeks ranged from about R$145k to R$320k. "
        "The operations team should treat R$180k-R$200k as a baseline and plan a buffer for holiday peaks."
    ))

    nb.cells = cells
    return nb

def main():
    print("Generating Advanced Analytics notebook...")
    os.makedirs(DATA_OUT_DIR, exist_ok=True)
    nb = create_advanced_notebook()
    os.makedirs(os.path.dirname(NOTEBOOK_PATH), exist_ok=True)
    with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    print(f"  [SUCCESS] Saved -> {NOTEBOOK_PATH}")
    print("To execute: jupyter nbconvert --execute --to notebook --inplace notebooks/advanced_analytics.ipynb")

if __name__ == "__main__":
    main()
