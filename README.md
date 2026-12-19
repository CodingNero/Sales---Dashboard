# 📊 E-Commerce Sales Analytics Platform

An end-to-end data engineering and analytics platform built around the **Brazilian E-Commerce Public Dataset (Olist)**. This project encompasses data ingestion, exploratory data analysis (EDA), advanced customer analytics (Cohort & RFM), and an interactive **Python Dash** dashboard.

---

## 🗂️ Project Architecture

```
sales-dashboard/
│
├── data/
│   ├── olist_*_dataset.csv   # (Not tracked) Raw Olist CSV files
│   ├── outputs/              # Generated RFM and Forecast CSVs
│   └── cleaned_olist.csv     # Master cleaned dataset
│
├── notebooks/
│   ├── eda.ipynb                # Exploratory Data Analysis
│   └── advanced_analytics.ipynb # Cohort Retention, RFM, & Forecasting
│
├── scripts/
│   ├── data_ingestion.py                # Merges & cleans raw CSVs
│   ├── generate_eda_notebook.py         # Programmatically generates EDA notebook
│   └── generate_advanced_analytics.py   # Programmatically generates Advanced Analytics
│
├── app.py              # Interactive Dash Dashboard
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

---

## 🚀 Features & Pipeline Phases

### Phase 1: Data Ingestion & Cleaning
- **Script**: `scripts/data_ingestion.py`
- **Details**: Loads 6 disparate Olist CSV files (orders, items, payments, customers, products, sellers), merges them into a single master DataFrame, handles missing values, and engineers business columns (revenue, profit_proxy, delivery_days).
- **Output**: `data/cleaned_olist.csv`

### Phase 2: Exploratory Data Analysis (EDA)
- **Script**: `scripts/generate_eda_notebook.py`
- **Details**: Programmatically generates a Jupyter Notebook containing 8 professional-grade visualizations and business insights (e.g., Monthly Revenue Trend, Delivery Days by State, Peak Ordering Hours).

### Phase 3: Advanced Analytics
- **Script**: `scripts/generate_advanced_analytics.py`
- **Details**: Generates a notebook for deeper analytical capabilities:
  - **Cohort Retention Analysis**: Heatmap tracking customer retention month-over-month.
  - **RFM Segmentation**: Classifies customers into segments (Champions, At Risk, Hibernating) using Recency, Frequency, and Monetary scores.
  - **Revenue Forecasting**: Predicts future weekly revenue using Holt-Winters Exponential Smoothing.
- **Outputs**: `data/outputs/rfm_segments.csv`, `data/outputs/revenue_forecast.csv`

### Phase 4: Interactive Dashboard
- **Script**: `app.py`
- **Details**: A fully responsive web dashboard built with Python Dash and Plotly. Reads `data/cleaned_olist.csv` (run Phase 1 first) and shows revenue, orders, delivery time and late-delivery KPIs and charts, filterable by customer region, product category, payment method and month.

---

## ⚙️ Quick Start Guide

**You need:** Git and Python (tested on 3.13).

### 1. Clone & Setup Environment
```bash
git clone https://github.com/CodingNero/Sales---Dashboard.git
cd Sales---Dashboard

# Create and activate virtual environment
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Download the Data
The raw data is not in this repo. Download the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle (free account needed), unzip it, and put these 6 files directly in `data/`:

- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_customers_dataset.csv`
- `olist_products_dataset.csv`
- `olist_sellers_dataset.csv`

### 4. Run the Pipeline

**Step A: Ingest and Clean Data** (required)
```bash
python scripts/data_ingestion.py
```

**Step B: Generate and Run Notebooks** (optional, the dashboard does not need them)
```bash
python scripts/generate_eda_notebook.py
jupyter nbconvert --execute --to notebook --inplace notebooks/eda.ipynb

python scripts/generate_advanced_analytics.py
jupyter nbconvert --execute --to notebook --inplace notebooks/advanced_analytics.ipynb
```

**Step C: Launch Dashboard**
```bash
python app.py
```
Open your browser to `http://localhost:8050`.

---

## 🛠️ Tech Stack

- **Data Processing**: Pandas, NumPy
- **Visualisation**: Matplotlib, Seaborn, Plotly
- **Advanced Analytics**: Statsmodels
- **Web Dashboard**: Dash, Dash Bootstrap Components
- **Automation**: nbformat, nbconvert

---

## 📄 License
This project is open source and available under the MIT License.
