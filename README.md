# 📊 Sales Analytics Dashboard

An interactive, enterprise-grade Sales Analytics Dashboard built with **Python Dash** and **Plotly**. Fully self-contained — no external database or CSV files required. Run with a single command.

---

## 🖥️ Preview

| Feature | Details |
|---|---|
| Framework | Python Dash + Dash Bootstrap Components |
| Charts | Plotly Express & Plotly Graph Objects |
| Data | Synthetic (500 rows, auto-generated) |
| Interactivity | Real-time filtering via Dash callbacks |
| Deployment | Local server · `http://localhost:8050` |

---

## ✨ Features

- **5 KPI Metric Cards** — Total Revenue, Units Sold, Avg Profit Margin, Top Region, Monthly Growth Rate
- **5 Interactive Charts** — Line trend, Donut, Horizontal bar, Scatter with regression, Grouped bar
- **Live Filters** — Region, Product Category, Customer Segment, Date Range slider
- **Reset Button** — Clears all filters instantly
- **Top 10 Transactions Table** — Colour-coded profit margin (green / amber / red)
- **Fully Responsive** — Bootstrap grid adapts to screen size
- **No External Data** — All 500 rows generated via NumPy with a fixed seed for reproducibility

---

## 🗂️ Project Structure

```
sales-dashboard/
│
├── app.py          # Main application (single file — all code lives here)
└── README.md       # This file
```

---

## ⚙️ Requirements

| Package | Version |
|---|---|
| dash | 2.14.2 |
| dash-bootstrap-components | 1.5.0 |
| plotly | 5.18.0 |
| pandas | 2.1.4 |
| numpy | 1.26.2 |

> Python 3.8 or higher is recommended.

---

## 🚀 Quick Start

### 1. Clone or download the project

```bash
git clone https://github.com/your-username/sales-dashboard.git
cd sales-dashboard
```

### 2. (Optional) Create a virtual environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install dash==2.14.2 dash-bootstrap-components==1.5.0 plotly==5.18.0 pandas==2.1.4 numpy==1.26.2
```

Or install all at once:

```bash
pip install dash dash-bootstrap-components plotly pandas numpy
```

### 4. Run the app

```bash
python app.py
```

### 5. Open in your browser

```
http://localhost:8050
```

---

## 📈 Dashboard Sections

### KPI Cards (Top Row)

| Card | Metric | Colour |
|---|---|---|
| Total Revenue | Sum of all Sales Amount (₹) | Blue |
| Total Units Sold | Sum of all Units Sold | Orange |
| Avg Profit Margin | Mean Profit Margin % | Green |
| Top Region | Region with highest revenue | Violet |
| Monthly Growth | % change from Jan to Dec | Amber |

### Charts

**1. Monthly Revenue Trend** — Smooth spline line chart with filled area. Shows how total revenue changed across all 12 months of 2023.

**2. Revenue by Category** — Donut chart breaking down total revenue share across Electronics, Clothing, Food, Furniture, and Sports.

**3. Sales by Region** — Horizontal bar chart comparing North, South, East, and West regions, sorted by performance.

**4. Profit Margin vs Discount** — Scatter plot of every transaction, colour-coded by category, with a linear regression trendline calculated using `numpy.polyfit`.

**5. Salesperson Performance** — Grouped bar chart showing each salesperson's revenue split by Retail, Wholesale, and Online customer segments.

### Data Table

Displays the top 10 transactions by Sales Amount with conditional formatting on the Profit Margin % column:

- 🟢 **Green** — Profit Margin > 20%
- 🟡 **Amber** — Profit Margin 10% – 20%
- 🔴 **Red** — Profit Margin < 10%

---

## 🎛️ Filters

All charts and KPI cards update simultaneously when any filter changes.

| Filter | Type | Options |
|---|---|---|
| Region | Multi-select dropdown | North, South, East, West |
| Product Category | Multi-select dropdown | Electronics, Clothing, Food, Furniture, Sports |
| Customer Segment | Single-select dropdown | All, Retail, Wholesale, Online |
| Date Range | Range slider | Month 1 (Jan) to Month 12 (Dec) |

Click **Reset Filters** to restore all filters to their default state.

---

## 🧠 How It Works

### Data Generation

The dashboard uses **synthetic data** generated entirely inside `app.py` using `numpy` and `pandas`. A fixed random seed (`np.random.seed(42)`) ensures the data is identical every time the app runs — this is called **reproducibility**, a core principle in data science.

```python
np.random.seed(42)
df = pd.DataFrame({
    'Sales Amount': np.random.randint(500, 50001, 500),
    'Profit Margin %': np.round(np.random.uniform(5, 40, 500), 2),
    ...
})
```

### Dash Callbacks

Interactivity is powered by **Dash callbacks** — Python decorators that link UI components. When a filter input changes, Dash automatically calls the callback function and pushes updated figures and values to the output components, all without writing any JavaScript.

```python
@app.callback(
    [Output('kpi-revenue', 'children'), Output('chart-monthly-revenue', 'figure'), ...],
    [Input('filter-region', 'value'), Input('filter-month', 'value'), ...]
)
def update_dashboard(selected_regions, month_range, ...):
    dff = df.copy()  # Always copy — never modify the original
    ...
    return kpi_value, fig1, fig2, ...
```

### Regression Trendline

The trendline on the scatter plot is computed manually using NumPy's polynomial fitting:

```python
m, b = np.polyfit(x_vals, y_vals, 1)   # Fit degree-1 polynomial (line)
y_trend = m * x_trend + b              # y = mx + b
```

---

## 🔧 Customisation

**To connect real data**, replace the synthetic data block (Section 1 in `app.py`) with:

```python
# From CSV
df = pd.read_csv('your_data.csv')

# From SQL database
import sqlalchemy
engine = sqlalchemy.create_engine('your_connection_string')
df = pd.read_sql('SELECT * FROM sales', engine)
```

**To change colours**, edit the `COLORS` dictionary at the top of `app.py`:

```python
COLORS = {
    'blue': '#2563EB',
    'orange': '#F97316',
    ...
}
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| [Dash](https://dash.plotly.com/) | Web framework for Python analytics apps |
| [Plotly](https://plotly.com/python/) | Interactive charting library |
| [Dash Bootstrap Components](https://dash-bootstrap-components.opensource.faculty.ai/) | Responsive Bootstrap grid and UI components |
| [Pandas](https://pandas.pydata.org/) | Data manipulation and aggregation |
| [NumPy](https://numpy.org/) | Numerical computation and random data generation |

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 👤 Author

Built as a data science portfolio project demonstrating end-to-end dashboard development with Python.
