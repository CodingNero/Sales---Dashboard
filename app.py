"""
requirements.txt
dash==2.14.2
dash-bootstrap-components==1.5.0
plotly==5.18.0
pandas==2.1.4
numpy==1.26.2
"""

import dash
from dash import dcc, html, dash_table, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# ==========================================
# 1. GENERATE SYNTHETIC DATA
# ==========================================
# Use seed for reproducibility
np.random.seed(42)
n_rows = 500

# Generate random dates across 2023
start_date = pd.to_datetime('2023-01-01')
end_date = pd.to_datetime('2023-12-31')
days_diff = (end_date - start_date).days
random_days = np.random.randint(0, days_diff + 1, n_rows)

dates = start_date + pd.to_timedelta(random_days, unit='d')
regions = ['North', 'South', 'East', 'West']
categories = ['Electronics', 'Clothing', 'Food', 'Furniture', 'Sports']
salespersons = [f'Salesperson {i}' for i in range(1, 11)]
segments = ['Retail', 'Wholesale', 'Online']

# Create DataFrame
df = pd.DataFrame({
    'Date': dates,
    'Region': np.random.choice(regions, n_rows),
    'Product Category': np.random.choice(categories, n_rows),
    'Sales Amount': np.random.randint(500, 50001, n_rows),
    'Units Sold': np.random.randint(1, 101, n_rows),
    'Salesperson': np.random.choice(salespersons, n_rows),
    'Customer Segment': np.random.choice(segments, n_rows),
    'Profit Margin %': np.round(np.random.uniform(5, 40, n_rows), 2),
    'Discount %': np.round(np.random.uniform(0, 30, n_rows), 2)
})

# Sort by date and extract month information for aggregations
df = df.sort_values('Date').reset_index(drop=True)
df['Month'] = df['Date'].dt.month
df['Month Name'] = df['Date'].dt.strftime('%b')

# ==========================================
# 2. INITIALIZE DASH APP
# ==========================================
print("Dashboard running at http://localhost:8050")

# Initialize app with Bootstrap theme and Google Fonts
app = dash.Dash(__name__, external_stylesheets=[
    dbc.themes.BOOTSTRAP,
    "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Outfit:wght@400;500;600;700&display=swap"
])

# Set browser tab title
app.title = "Sales Analytics Dashboard"

# Define accent colors
COLORS = {
    'blue': '#3B82F6',    # Corporate Blue
    'orange': '#F43F5E',  # Rose
    'green': '#0D9488',   # Teal
    'violet': '#4F46E5',  # Indigo
    'amber': '#0EA5E9',   # Sky
    'bg': '#F8FAFC'       # Slate 50
}

# Map categories to colors consistently
CATEGORY_COLORS = {
    'Electronics': COLORS['blue'],
    'Clothing': COLORS['orange'],
    'Food': COLORS['green'],
    'Furniture': COLORS['violet'],
    'Sports': COLORS['amber']
}

# ==========================================
# 3. COMPONENT DEFINITIONS
# ==========================================

def make_kpi_card(id_val, title, border_color, bg_color):
    """Helper function to create styled KPI cards"""
    return dbc.Card(
        dbc.CardBody([
            html.H6(title, className="text-muted text-uppercase mb-1", style={"fontFamily": "Plus Jakarta Sans", "fontSize": "17px", "fontWeight": "600"}),
            html.H3(id=id_val, className="mb-0", style={"fontFamily": "Outfit", "fontWeight": "700", "color": "#1f2937", "fontSize": "42px"})
        ]),
        style={
            "borderLeft": f"5px solid {border_color}",
            "backgroundColor": bg_color,
            "borderRadius": "10px",
            "boxShadow": "0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06)",
            "borderTop": "1px solid #e5e7eb",
            "borderRight": "1px solid #e5e7eb",
            "borderBottom": "1px solid #e5e7eb",
            "height": "100%"
        }
    )

# Top Header with gradient
header = html.Div(
    style={
        "background": f"linear-gradient(90deg, {COLORS['violet']} 0%, {COLORS['blue']} 100%)",
        "padding": "20px 40px",
        "color": "white",
        "boxShadow": "0 4px 6px -1px rgba(0,0,0,0.1)"
    },
    children=[
        html.H2("Sales Analytics Dashboard", style={"margin": "0", "fontFamily": "Outfit", "fontWeight": "700", "fontSize": "42px"}),
        html.P("Enterprise Performance Overview", style={"margin": "0", "fontFamily": "Plus Jakarta Sans", "opacity": "0.9", "fontSize": "20px"})
    ]
)

# Filters container
filters = dbc.Card(
    dbc.CardBody([
        dbc.Row([
            dbc.Col([
                html.Label("Region", style={"fontFamily": "Plus Jakarta Sans", "fontWeight": "600", "fontSize": "18px"}),
                dcc.Dropdown(
                    id='filter-region',
                    options=[{'label': r, 'value': r} for r in regions],
                    multi=True,
                    placeholder="All Regions",
                    style={"fontFamily": "Plus Jakarta Sans", "fontSize": "18px"}
                )
            ], md=3, className="mb-2 mb-md-0"),
            dbc.Col([
                html.Label("Product Category", style={"fontFamily": "Plus Jakarta Sans", "fontWeight": "600", "fontSize": "18px"}),
                dcc.Dropdown(
                    id='filter-category',
                    options=[{'label': c, 'value': c} for c in categories],
                    multi=True,
                    placeholder="All Categories",
                    style={"fontFamily": "Plus Jakarta Sans", "fontSize": "18px"}
                )
            ], md=3, className="mb-2 mb-md-0"),
            dbc.Col([
                html.Label("Customer Segment", style={"fontFamily": "Plus Jakarta Sans", "fontWeight": "600", "fontSize": "18px"}),
                dcc.Dropdown(
                    id='filter-segment',
                    options=[{'label': 'All', 'value': 'All'}] + [{'label': s, 'value': s} for s in segments],
                    value='All',
                    clearable=False,
                    style={"fontFamily": "Plus Jakarta Sans", "fontSize": "18px"}
                )
            ], md=2, className="mb-2 mb-md-0"),
            dbc.Col([
                html.Label("Date Range (Months)", style={"fontFamily": "Plus Jakarta Sans", "fontWeight": "600", "fontSize": "18px"}),
                dcc.RangeSlider(
                    id='filter-month',
                    min=1, max=12, step=1,
                    marks={i: {'label': str(i), 'style': {'fontFamily': 'Plus Jakarta Sans', 'color': '#6b7280'}} for i in range(1, 13)},
                    value=[1, 12]
                )
            ], md=3, className="mb-2 mb-md-0"),
            dbc.Col([
                html.Button(
                    "Reset Filters", 
                    id='reset-btn', 
                    n_clicks=0,
                    style={
                        "width": "100%", "marginTop": "24px", "backgroundColor": COLORS['orange'], 
                        "color": "white", "border": "none", "padding": "8px 16px", 
                        "borderRadius": "6px", "fontFamily": "Plus Jakarta Sans", "fontWeight": "600", "fontSize": "18px",
                        "cursor": "pointer", "boxShadow": "0 2px 4px rgba(0,0,0,0.1)"
                    }
                )
            ], md=1)
        ], className="align-items-center")
    ]),
    style={"margin": "20px 40px", "borderRadius": "10px", "border": "1px solid #e5e7eb", "boxShadow": "0 2px 10px rgba(0,0,0,0.02)"}
)

# ==========================================
# 4. APP LAYOUT
# ==========================================

# Base styles for charts cards
chart_card_style = {"borderRadius": "10px", "border": "1px solid #e5e7eb", "boxShadow": "0 2px 10px rgba(0,0,0,0.02)", "height": "100%"}

app.layout = html.Div(style={"backgroundColor": COLORS['bg'], "minHeight": "100vh", "paddingBottom": "40px", "overflowX": "hidden"}, children=[
    header,
    filters,
    
    html.Div(style={"padding": "0 40px"}, children=[
        # Top Row: KPIs
        dbc.Row([
            dbc.Col(make_kpi_card('kpi-revenue', 'Total Revenue', COLORS['blue'], '#F1F5F9'), width=12, md=True, className="mb-4"),
            dbc.Col(make_kpi_card('kpi-units', 'Total Units Sold', COLORS['orange'], '#FFF1F2'), width=12, md=True, className="mb-4"),
            dbc.Col(make_kpi_card('kpi-margin', 'Avg Profit Margin', COLORS['green'], '#F0FDFA'), width=12, md=True, className="mb-4"),
            dbc.Col(make_kpi_card('kpi-region', 'Top Region', COLORS['violet'], '#EEF2FF'), width=12, md=True, className="mb-4"),
            dbc.Col(make_kpi_card('kpi-growth', 'Monthly Growth (Dec vs Jan)', COLORS['amber'], '#F0F9FF'), width=12, md=True, className="mb-4")
        ]),
        
        # Middle Row 1: Charts
        dbc.Row([
            dbc.Col(
                dbc.Card(dbc.CardBody([dcc.Graph(id='chart-monthly-revenue', config={'displayModeBar': False})]), style=chart_card_style),
                md=6, className="mb-4"
            ),
            dbc.Col(
                dbc.Card(dbc.CardBody([dcc.Graph(id='chart-category-revenue', config={'displayModeBar': False})]), style=chart_card_style),
                md=6, className="mb-4"
            )
        ]),
        
        # Middle Row 2: Charts
        dbc.Row([
            dbc.Col(
                dbc.Card(dbc.CardBody([dcc.Graph(id='chart-region-sales', config={'displayModeBar': False})]), style=chart_card_style),
                md=6, className="mb-4"
            ),
            dbc.Col(
                dbc.Card(dbc.CardBody([dcc.Graph(id='chart-scatter', config={'displayModeBar': False})]), style=chart_card_style),
                md=6, className="mb-4"
            )
        ]),
        
        # Wide Row: Salesperson Performance
        dbc.Row([
            dbc.Col(
                dbc.Card(dbc.CardBody([dcc.Graph(id='chart-salesperson', config={'displayModeBar': False})]), style=chart_card_style),
                width=12, className="mb-4"
            )
        ]),
        
        # Bottom Row: Data Table
        dbc.Card(
            dbc.CardBody([
                html.H5("Top 10 Transactions", style={"fontFamily": "Outfit", "fontWeight": "600", "marginBottom": "20px", "color": "#1f2937", "fontSize": "28px"}),
                dash_table.DataTable(
                    id='data-table',
                    page_action='none',
                    style_table={'overflowX': 'auto', 'minWidth': '100%'},
                    style_header={
                        'backgroundColor': '#f3f4f6',
                        'fontWeight': '600',
                        'fontFamily': 'Plus Jakarta Sans',
                        'fontSize': '16px',
                        'border': 'none',
                        'borderBottom': '2px solid #d1d5db',
                        'color': '#374151'
                    },
                    style_cell={
                        'fontFamily': 'Plus Jakarta Sans',
                        'fontSize': '16px',
                        'textAlign': 'left',
                        'padding': '14px 16px',
                        'border': 'none',
                        'borderBottom': '1px solid #f3f4f6',
                        'color': '#4b5563'
                    }
                )
            ]),
            style=chart_card_style, className="mb-4"
        ),
        
        # Footer
        html.Div(
            "Sales Analytics Dashboard | Built with Python Dash & Plotly | 2024",
            style={"textAlign": "center", "color": "#9ca3af", "fontFamily": "Plus Jakarta Sans", "fontSize": "18px", "paddingTop": "20px", "borderTop": "1px solid #e5e7eb"}
        )
    ])
])

# ==========================================
# 5. CALLBACKS (INTERACTIVITY)
# ==========================================

# Callback to reset filters
@app.callback(
    [
        Output('filter-region', 'value'),
        Output('filter-category', 'value'),
        Output('filter-segment', 'value'),
        Output('filter-month', 'value')
    ],
    Input('reset-btn', 'n_clicks'),
    prevent_initial_call=True
)
def reset_filters(n):
    return [], [], 'All', [1, 12]

# Main callback to update all KPIs and Charts based on filters
@app.callback(
    [
        Output('kpi-revenue', 'children'),
        Output('kpi-units', 'children'),
        Output('kpi-margin', 'children'),
        Output('kpi-region', 'children'),
        Output('kpi-growth', 'children'),
        Output('chart-monthly-revenue', 'figure'),
        Output('chart-category-revenue', 'figure'),
        Output('chart-region-sales', 'figure'),
        Output('chart-scatter', 'figure'),
        Output('chart-salesperson', 'figure'),
        Output('data-table', 'data'),
        Output('data-table', 'style_data_conditional')
    ],
    [
        Input('filter-region', 'value'),
        Input('filter-category', 'value'),
        Input('filter-segment', 'value'),
        Input('filter-month', 'value')
    ]
)
def update_dashboard(selected_regions, selected_categories, selected_segment, month_range):
    # Apply dynamic filters
    dff = df.copy()
    
    if selected_regions:
        dff = dff[dff['Region'].isin(selected_regions)]
    if selected_categories:
        dff = dff[dff['Product Category'].isin(selected_categories)]
    if selected_segment and selected_segment != 'All':
        dff = dff[dff['Customer Segment'] == selected_segment]
        
    start_m, end_m = month_range
    dff = dff[(dff['Month'] >= start_m) & (dff['Month'] <= end_m)]
    
    # Standard Layout template for all charts
    layout_template = dict(
        font=dict(family="Plus Jakarta Sans", color="#4b5563", size=16),
        margin=dict(t=50, l=20, r=20, b=20),
        plot_bgcolor='white',
        paper_bgcolor='white',
        title_font=dict(family="Outfit", size=26, color="#1f2937")
    )
    
    # Handle empty dataframe gracefully
    if dff.empty:
        empty_fig = go.Figure()
        empty_fig.add_annotation(text="No data available for selected filters", showarrow=False, font=dict(size=24, family="Plus Jakarta Sans", color="#9ca3af"))
        empty_fig.update_layout(paper_bgcolor='white', plot_bgcolor='white', xaxis=dict(visible=False), yaxis=dict(visible=False))
        return "₹0", "0", "0%", "N/A", "N/A", empty_fig, empty_fig, empty_fig, empty_fig, empty_fig, [], []

    # --- 1. CALCULATE KPIs ---
    tot_rev = dff['Sales Amount'].sum()
    kpi_rev = f"₹{tot_rev:,.0f}"
    
    kpi_units = f"{dff['Units Sold'].sum():,}"
    
    avg_margin = dff['Profit Margin %'].mean()
    kpi_margin = f"{avg_margin:.1f}%"
    
    # Handle top region safely
    region_sums = dff.groupby('Region')['Sales Amount'].sum()
    top_region = region_sums.idxmax() if not region_sums.empty else "N/A"
    
    # Calculate Monthly Growth Rate % (Dec vs Jan) based on currently filtered data
    jan_sales = dff[dff['Month'] == 1]['Sales Amount'].sum()
    dec_sales = dff[dff['Month'] == 12]['Sales Amount'].sum()
    if jan_sales > 0:
        growth = ((dec_sales - jan_sales) / jan_sales) * 100
        kpi_growth = f"{growth:+.1f}%"
    else:
        kpi_growth = "N/A"
        
    # --- 2. GENERATE CHARTS ---
    
    # Chart 1: Monthly Revenue Trend (Line Chart)
    monthly_sales = dff.groupby(['Month', 'Month Name'])['Sales Amount'].sum().reset_index()
    monthly_sales = monthly_sales.sort_values('Month')
    fig1 = px.line(
        monthly_sales, x='Month Name', y='Sales Amount', 
        title="Monthly Revenue Trend 2023"
    )
    fig1.update_traces(
        line=dict(color=COLORS['blue'], width=3, shape='spline'),
        marker=dict(size=8, color=COLORS['blue'], symbol='circle'),
        mode='lines+markers',
        fill='tozeroy', fillcolor='rgba(79, 70, 229, 0.15)',
        hovertemplate="<b>%{x}</b><br>Revenue: ₹%{y:,.0f}<extra></extra>"
    )
    fig1.update_layout(**layout_template)
    fig1.update_xaxes(title="", showgrid=False)
    fig1.update_yaxes(title="", showgrid=True, gridcolor='#f3f4f6')
    
    # Chart 2: Revenue by Category (Donut Chart)
    cat_sales = dff.groupby('Product Category')['Sales Amount'].sum().reset_index()
    fig2 = px.pie(
        cat_sales, names='Product Category', values='Sales Amount', hole=0.6,
        title="Revenue by Category",
        color='Product Category',
        color_discrete_map=CATEGORY_COLORS
    )
    fig2.update_traces(
        textinfo='percent', textposition='outside', 
        hovertemplate="<b>%{label}</b><br>Revenue: ₹%{value:,.0f}<extra></extra>",
        marker=dict(line=dict(color='#ffffff', width=2))
    )
    fig2.update_layout(
        **layout_template,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
    )
    
    # Chart 3: Region-wise Sales (Horizontal Bar Chart)
    reg_sales = dff.groupby('Region')['Sales Amount'].sum().reset_index().sort_values('Sales Amount', ascending=True)
    fig3 = px.bar(
        reg_sales, y='Region', x='Sales Amount', orientation='h',
        title="Sales by Region", text='Sales Amount',
        color='Region',
        color_discrete_sequence=[COLORS['blue'], COLORS['orange'], COLORS['green'], COLORS['violet']]
    )
    fig3.update_traces(
        texttemplate='₹%{text:,.2s}', textposition='outside',
        hovertemplate="<b>%{y}</b><br>Sales: ₹%{x:,.0f}<extra></extra>",
        marker_line_width=0
    )
    fig3.update_layout(**layout_template, showlegend=False)
    # Give some room for labels on the right
    max_val = reg_sales['Sales Amount'].max() if not reg_sales.empty else 100
    fig3.update_xaxes(title="", showgrid=False, range=[0, max_val * 1.2])
    fig3.update_yaxes(title="", showgrid=False)
    
    # Chart 4: Profit Margin vs Discount Analysis (Scatter Plot with Regression)
    fig4 = px.scatter(
        dff, x='Discount %', y='Profit Margin %', color='Product Category',
        color_discrete_map=CATEGORY_COLORS,
        hover_data=['Salesperson', 'Region', 'Sales Amount'],
        title="Profit Margin vs Discount Analysis"
    )
    fig4.update_traces(marker=dict(size=9, opacity=0.8, line=dict(width=1, color='White')))
    
    # Add linear regression trendline manually using numpy
    if len(dff) > 1:
        x_vals = dff['Discount %'].values
        y_vals = dff['Profit Margin %'].values
        m, b = np.polyfit(x_vals, y_vals, 1)
        x_trend = np.array([x_vals.min(), x_vals.max()])
        y_trend = m * x_trend + b
        
        fig4.add_trace(
            go.Scatter(
                x=x_trend, y=y_trend, 
                mode='lines', 
                line=dict(color='#ef4444', dash='dash', width=2),
                name='Trendline',
                showlegend=False,
                hoverinfo='skip'
            )
        )
        
    fig4.update_layout(**layout_template)
    fig4.update_xaxes(title="Discount %", showgrid=True, gridcolor='#f3f4f6')
    fig4.update_yaxes(title="Profit Margin %", showgrid=True, gridcolor='#f3f4f6')
    
    # Chart 5: Salesperson Performance (Grouped Bar Chart)
    sp_sales = dff.groupby(['Salesperson', 'Customer Segment'])['Sales Amount'].sum().reset_index()
    # Sort salespersons by total sales descending
    sp_total = sp_sales.groupby('Salesperson')['Sales Amount'].sum().sort_values(ascending=False).index
    sp_sales['Salesperson'] = pd.Categorical(sp_sales['Salesperson'], categories=sp_total, ordered=True)
    sp_sales = sp_sales.sort_values('Salesperson')
    
    fig5 = px.bar(
        sp_sales, x='Salesperson', y='Sales Amount', color='Customer Segment', barmode='group',
        color_discrete_map={'Retail': COLORS['blue'], 'Wholesale': COLORS['green'], 'Online': COLORS['orange']},
        title="Salesperson Performance by Customer Segment"
    )
    fig5.update_traces(marker_line_width=0, hovertemplate="<b>%{x}</b> (%{data.name})<br>Sales: ₹%{y:,.0f}<extra></extra>")
    fig5.update_layout(
        **layout_template, 
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5, title="")
    )
    fig5.update_xaxes(title="", showgrid=False)
    fig5.update_yaxes(title="", showgrid=True, gridcolor='#f3f4f6')
    
    # --- 3. PREPARE DATA TABLE ---
    top_10 = dff.nlargest(10, 'Sales Amount').copy()
    top_10['Date'] = top_10['Date'].dt.strftime('%Y-%m-%d')
    # Format currency and numbers for presentation
    top_10['Sales Amount'] = top_10['Sales Amount'].apply(lambda x: f"₹{x:,.2f}")
    top_10['Profit Margin %'] = top_10['Profit Margin %'].apply(lambda x: round(x, 1))
    
    table_data = top_10[['Date', 'Salesperson', 'Region', 'Product Category', 'Sales Amount', 'Profit Margin %']].to_dict('records')
    
    # Conditional formatting for Profit Margin % column
    style_data_conditional = [
        {
            'if': {
                'filter_query': '{Profit Margin %} > 20',
                'column_id': 'Profit Margin %'
            },
            'backgroundColor': '#d1fae5', # light emerald
            'color': '#065f46',
            'fontWeight': '600'
        },
        {
            'if': {
                'filter_query': '{Profit Margin %} < 10',
                'column_id': 'Profit Margin %'
            },
            'backgroundColor': '#fee2e2', # light red
            'color': '#991b1b',
            'fontWeight': '600'
        },
        {
            'if': {
                'filter_query': '{Profit Margin %} >= 10 && {Profit Margin %} <= 20',
                'column_id': 'Profit Margin %'
            },
            'backgroundColor': '#fef3c7', # light amber
            'color': '#92400e',
            'fontWeight': '600'
        }
    ]
    
    return kpi_rev, kpi_units, kpi_margin, top_region, kpi_growth, fig1, fig2, fig3, fig4, fig5, table_data, style_data_conditional

# ==========================================
# 6. RUN SERVER
# ==========================================
if __name__ == '__main__':
    app.run(debug=True)
