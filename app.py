"""
Phase 4 — Interactive Dashboard
================================
Dash app built on data/cleaned_olist.csv (one row per delivered order item).
Run scripts/data_ingestion.py first, then:  python app.py
"""

import os

import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, dash_table, dcc, html

# ==========================================
# 1. LOAD DATA
# ==========================================
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "cleaned_olist.csv")

STATE_REGION = {
    state: region
    for region, states in {
        "North": "AC AM AP PA RO RR TO",
        "Northeast": "AL BA CE MA PB PE PI RN SE",
        "Central-West": "DF GO MS MT",
        "Southeast": "ES MG RJ SP",
        "South": "PR RS SC",
    }.items()
    for state in states.split()
}

# Monthly late rates based on fewer orders than this are too noisy to plot
MIN_ORDERS_FOR_RATE = 30


def pretty(name):
    """health_beauty -> Health beauty"""
    return str(name).replace("_", " ").capitalize()


def load_data():
    if not os.path.exists(DATA_PATH):
        raise SystemExit(
            f"Missing {DATA_PATH}\nRun this first: python scripts/data_ingestion.py"
        )
    data = pd.read_csv(
        DATA_PATH,
        usecols=[
            "order_id", "order_purchase_timestamp", "order_month",
            "product_category_name_english", "customer_state", "payment_type",
            "revenue", "delivery_days", "is_late",
        ],
        parse_dates=["order_purchase_timestamp"],
    )
    data["region"] = data["customer_state"].map(STATE_REGION)
    data["category"] = data["product_category_name_english"].map(pretty)
    data["payment"] = data["payment_type"].map(pretty)
    return data


df = load_data()

# Every calendar month in the data's range, including any without orders
MONTHS = [
    str(m) for m in pd.period_range(df["order_month"].min(), df["order_month"].max(), freq="M")
]
MONTH_LABELS = [pd.Period(m).strftime("%b %Y") for m in MONTHS]
df["month_idx"] = df["order_month"].map({m: i for i, m in enumerate(MONTHS)})
FULL_RANGE = [0, len(MONTHS) - 1]

REGIONS = sorted(df["region"].dropna().unique())
CATEGORIES = sorted(df["category"].unique())
PAYMENTS = sorted(df["payment"].unique())

# ==========================================
# 2. INITIALIZE DASH APP
# ==========================================
app = dash.Dash(__name__, external_stylesheets=[
    dbc.themes.BOOTSTRAP,
    "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Outfit:wght@400;500;600;700&display=swap",
])
app.title = "Sales Analytics Dashboard"

COLORS = {
    "blue": "#3B82F6",
    "rose": "#F43F5E",
    "teal": "#0D9488",
    "violet": "#4F46E5",
    "sky": "#0EA5E9",
    "bg": "#F8FAFC",
    "ink": "#1f2937",
    "muted": "#4b5563",
    "grid": "#f3f4f6",
}
BODY_FONT = "Plus Jakarta Sans"
TITLE_FONT = "Outfit"

# ==========================================
# 3. COMPONENT DEFINITIONS
# ==========================================
label_style = {"fontFamily": BODY_FONT, "fontWeight": "600", "fontSize": "16px"}
control_style = {"fontFamily": BODY_FONT, "fontSize": "16px"}
card_style = {
    "borderRadius": "10px", "border": "1px solid #e5e7eb",
    "boxShadow": "0 2px 10px rgba(0,0,0,0.02)", "height": "100%",
}


def make_kpi_card(id_val, title, border_color, bg_color):
    return dbc.Col(
        dbc.Card(
            dbc.CardBody([
                html.H6(title, className="text-muted text-uppercase mb-1",
                        style={"fontFamily": BODY_FONT, "fontSize": "14px", "fontWeight": "600"}),
                html.H3(id=id_val, className="mb-0",
                        style={"fontFamily": TITLE_FONT, "fontWeight": "700",
                               "color": COLORS["ink"], "fontSize": "32px"}),
            ]),
            style={**card_style, "borderLeft": f"5px solid {border_color}", "backgroundColor": bg_color},
        ),
        xs=12, sm=6, lg=True, className="mb-4",
    )


def make_chart_card(graph_id):
    return dbc.Col(
        dbc.Card(dbc.CardBody(dcc.Graph(id=graph_id, config={"displayModeBar": False})), style=card_style),
        lg=6, className="mb-4",
    )


def make_dropdown(label, id_val, values, placeholder):
    return dbc.Col([
        html.Label(label, htmlFor=id_val, style=label_style),
        dcc.Dropdown(id=id_val, options=[{"label": v, "value": v} for v in values],
                     multi=True, placeholder=placeholder, style=control_style),
    ], md=4, className="mb-3")


header = html.Div(
    style={
        "background": f"linear-gradient(90deg, {COLORS['violet']} 0%, {COLORS['blue']} 100%)",
        "padding": "20px 40px", "color": "white", "boxShadow": "0 4px 6px -1px rgba(0,0,0,0.1)",
    },
    children=[
        html.H2("Sales Analytics Dashboard",
                style={"margin": "0", "fontFamily": TITLE_FONT, "fontWeight": "700", "fontSize": "42px"}),
        html.P(f"Olist Brazilian e-commerce · delivered orders, {MONTH_LABELS[0]} – {MONTH_LABELS[-1]}",
               style={"margin": "0", "fontFamily": BODY_FONT, "fontSize": "18px"}),
    ],
)

filters = dbc.Card(
    dbc.CardBody([
        dbc.Row([
            make_dropdown("Customer Region", "filter-region", REGIONS, "All Regions"),
            make_dropdown("Product Category", "filter-category", CATEGORIES, "All Categories"),
            make_dropdown("Payment Method", "filter-payment", PAYMENTS, "All Methods"),
        ]),
        dbc.Row([
            dbc.Col([
                html.Label(id="month-label", style=label_style),
                dcc.RangeSlider(
                    id="filter-month", min=FULL_RANGE[0], max=FULL_RANGE[1], step=1, value=FULL_RANGE,
                    marks={i: {"label": MONTH_LABELS[i], "style": {"fontFamily": BODY_FONT, "whiteSpace": "nowrap"}}
                           for i in range(1, len(MONTHS), 6)},
                ),
            ], md=9, lg=10),
            dbc.Col(
                html.Button("Reset Filters", id="reset-btn", n_clicks=0, style={
                    "width": "100%", "backgroundColor": COLORS["violet"], "color": "white", "border": "none",
                    "padding": "8px 12px", "borderRadius": "6px", "fontFamily": BODY_FONT,
                    "fontWeight": "600", "fontSize": "16px", "whiteSpace": "nowrap",
                }),
                md=3, lg=2,
            ),
        ], className="align-items-center"),
    ]),
    style={"margin": "20px 40px", "borderRadius": "10px", "border": "1px solid #e5e7eb"},
)

# ==========================================
# 4. APP LAYOUT
# ==========================================
app.layout = html.Div(
    style={"backgroundColor": COLORS["bg"], "minHeight": "100vh", "paddingBottom": "40px", "overflowX": "hidden"},
    children=[
        header,
        filters,
        html.Div(style={"padding": "0 40px"}, children=[
            dbc.Row([
                make_kpi_card("kpi-revenue", "Total Revenue", COLORS["blue"], "#F1F5F9"),
                make_kpi_card("kpi-orders", "Orders", COLORS["rose"], "#FFF1F2"),
                make_kpi_card("kpi-aov", "Avg Order Value", COLORS["teal"], "#F0FDFA"),
                make_kpi_card("kpi-delivery", "Avg Delivery Time", COLORS["violet"], "#EEF2FF"),
                make_kpi_card("kpi-late", "Late Deliveries", COLORS["sky"], "#F0F9FF"),
            ]),
            dbc.Row([make_chart_card("chart-monthly-revenue"), make_chart_card("chart-category")]),
            dbc.Row([make_chart_card("chart-state"), make_chart_card("chart-payment")]),
            dbc.Row([make_chart_card("chart-delivery"), make_chart_card("chart-late")]),
            dbc.Card(
                dbc.CardBody([
                    html.H5("Top 10 Orders by Value", style={
                        "fontFamily": TITLE_FONT, "fontWeight": "600", "marginBottom": "20px",
                        "color": COLORS["ink"], "fontSize": "24px"}),
                    dash_table.DataTable(
                        id="data-table",
                        page_action="none",
                        style_table={"overflowX": "auto", "minWidth": "100%"},
                        style_header={
                            "backgroundColor": "#f3f4f6", "fontWeight": "600", "fontFamily": BODY_FONT,
                            "fontSize": "15px", "border": "none", "borderBottom": "2px solid #d1d5db",
                            "color": "#374151"},
                        style_cell={
                            "fontFamily": BODY_FONT, "fontSize": "15px", "textAlign": "left",
                            "padding": "12px 16px", "border": "none", "borderBottom": "1px solid #f3f4f6",
                            "color": COLORS["muted"]},
                    ),
                ]),
                style=card_style, className="mb-4",
            ),
            html.Div(
                "Revenue = item price + freight. When a category is selected, order values count only "
                "that category's items. Data: Olist Brazilian E-Commerce Public Dataset.",
                style={"textAlign": "center", "color": "#6b7280", "fontFamily": BODY_FONT,
                       "fontSize": "15px", "paddingTop": "20px", "borderTop": "1px solid #e5e7eb"},
            ),
        ]),
    ],
)


# ==========================================
# 5. CHART HELPERS
# ==========================================
def style_figure(fig, title):
    fig.update_layout(
        title=title,
        title_font=dict(family=TITLE_FONT, size=22, color=COLORS["ink"]),
        font=dict(family=BODY_FONT, color=COLORS["muted"], size=14),
        margin=dict(t=60, l=20, r=20, b=20),
        plot_bgcolor="white", paper_bgcolor="white", showlegend=False, height=420,
    )
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    return fig


def empty_figure(title, message="No data for the selected filters"):
    fig = style_figure(go.Figure(), title)
    fig.add_annotation(text=message, showarrow=False, font=dict(size=18, color="#6b7280"))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


def bar_figure(series, title, text_format, hover):
    """Horizontal bars, largest on top. `series` must be sorted descending."""
    series = series.iloc[::-1]
    fig = go.Figure(go.Bar(
        x=series.tolist(), y=series.index.tolist(), orientation="h",
        marker=dict(color=COLORS["blue"]), width=0.65,
        texttemplate=text_format, textposition="outside", cliponaxis=False,
        hovertemplate=f"<b>%{{y}}</b><br>{hover}<extra></extra>",
    ))
    style_figure(fig, title)
    fig.update_xaxes(visible=False, range=[0, max(series.max(), 1e-9) * 1.18])
    fig.update_yaxes(showgrid=False, type="category", ticksuffix="  ")
    return fig


def line_figure(x, y, title, hover, fill=None, **yaxis):
    fig = go.Figure(go.Scatter(
        x=x, y=y, mode="lines+markers", line=dict(color=COLORS["blue"], width=2), marker=dict(size=8),
        fill=fill, fillcolor="rgba(59,130,246,0.10)",
        hovertemplate=f"<b>%{{x}}</b><br>{hover}<extra></extra>",
    ))
    style_figure(fig, title)
    fig.update_layout(hovermode="x")
    fig.update_xaxes(showgrid=False, type="category", nticks=8, categoryorder="array", categoryarray=x,
                     range=[-0.8, len(x) - 0.5], ticks="outside", ticklen=10, tickcolor="white")
    fig.update_yaxes(gridcolor=COLORS["grid"], rangemode="tozero", **yaxis)
    return fig


# ==========================================
# 6. CALLBACKS
# ==========================================
@app.callback(
    [Output("filter-region", "value"), Output("filter-category", "value"),
     Output("filter-payment", "value"), Output("filter-month", "value")],
    Input("reset-btn", "n_clicks"),
    prevent_initial_call=True,
)
def reset_filters(_):
    return [], [], [], FULL_RANGE


@app.callback(
    [Output("month-label", "children"),
     Output("kpi-revenue", "children"), Output("kpi-orders", "children"), Output("kpi-aov", "children"),
     Output("kpi-delivery", "children"), Output("kpi-late", "children"),
     Output("chart-monthly-revenue", "figure"), Output("chart-category", "figure"),
     Output("chart-state", "figure"), Output("chart-payment", "figure"),
     Output("chart-delivery", "figure"), Output("chart-late", "figure"),
     Output("data-table", "data")],
    [Input("filter-region", "value"), Input("filter-category", "value"),
     Input("filter-payment", "value"), Input("filter-month", "value")],
)
def update_dashboard(sel_regions, sel_categories, sel_payments, month_range):
    start, end = month_range
    month_label = f"Order Month: {MONTH_LABELS[start]} – {MONTH_LABELS[end]}"

    mask = df["month_idx"].between(start, end)
    for column, selected in (("region", sel_regions), ("category", sel_categories), ("payment", sel_payments)):
        if selected:
            mask &= df[column].isin(selected)
    items = df[mask]

    titles = ["Monthly Revenue", "Top 10 Categories by Revenue", "Top 10 States by Revenue",
              "Revenue by Payment Method", "Slowest 10 States (Avg Delivery Days)",
              f"Late Delivery Rate (months with {MIN_ORDERS_FOR_RATE}+ orders)"]
    if items.empty:
        return (month_label, "R$0", "0", "N/A", "N/A", "N/A", *[empty_figure(t) for t in titles], [])

    # Delivery metrics belong to the order, so count each order once
    orders = items.drop_duplicates("order_id")
    delivered = orders.dropna(subset=["delivery_days"])
    revenue = items["revenue"].sum()

    # --- Charts ---
    idx = range(start, end + 1)
    labels = MONTH_LABELS[start:end + 1]
    monthly = items.groupby("month_idx")["revenue"].sum().reindex(idx, fill_value=0)
    fig_monthly = line_figure(labels, monthly.tolist(), titles[0], "Revenue: R$%{y:,.0f}",
                              fill="tozeroy", tickprefix="R$")

    def revenue_by(column):
        return items.groupby(column)["revenue"].sum().sort_values(ascending=False).head(10)

    money = ("R$%{x:,.3s}", "Revenue: R$%{x:,.0f}")
    fig_category = bar_figure(revenue_by("category"), titles[1], *money)
    fig_state = bar_figure(revenue_by("customer_state"), titles[2], *money)
    fig_payment = bar_figure(revenue_by("payment"), titles[3], *money)

    if delivered.empty:
        kpi_delivery = kpi_late = "N/A"
        fig_delivery, fig_late = empty_figure(titles[4]), empty_figure(titles[5])
    else:
        kpi_delivery = f"{delivered['delivery_days'].mean():.1f} days"
        kpi_late = f"{delivered['is_late'].mean():.1%}"
        by_state = delivered.groupby("customer_state")["delivery_days"].mean()
        fig_delivery = bar_figure(by_state.sort_values(ascending=False).head(10), titles[4],
                                  "%{x:.1f}", "Average: %{x:.1f} days")
        late = delivered.groupby("month_idx")["is_late"].agg(["mean", "size"]).reindex(idx)
        rates = late["mean"].where(late["size"] >= MIN_ORDERS_FOR_RATE)
        if rates.notna().any():
            fig_late = line_figure(labels, [None if pd.isna(r) else r for r in rates], titles[5],
                                   "Late: %{y:.1%}", tickformat=".0%")
        else:
            fig_late = empty_figure(titles[5], "Too few orders per month")

    # --- Table ---
    order_value = items.groupby("order_id")["revenue"].sum().nlargest(10)
    details = (items.sort_values("revenue", ascending=False).drop_duplicates("order_id")
               .set_index("order_id").loc[order_value.index])
    table = [
        {
            "Date": row.order_purchase_timestamp.strftime("%Y-%m-%d"),
            "Order": order_id[:8],
            "State": row.customer_state,
            "Main Category": row.category,
            "Payment": row.payment,
            "Order Value": f"R${order_value[order_id]:,.2f}",
            "Delivery Days": "N/A" if pd.isna(row.delivery_days) else int(row.delivery_days),
            "Late": "Yes" if row.is_late else "No",
        }
        for order_id, row in details.iterrows()
    ]

    return (month_label, f"R${revenue:,.0f}", f"{len(orders):,}", f"R${revenue / len(orders):,.2f}",
            kpi_delivery, kpi_late, fig_monthly, fig_category, fig_state, fig_payment,
            fig_delivery, fig_late, table)


# ==========================================
# 7. RUN SERVER
# ==========================================
if __name__ == "__main__":
    print("Dashboard running at http://localhost:8050")
    app.run(debug=True)
