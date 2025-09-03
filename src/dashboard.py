from dash import Dash, dcc, html, Input, Output
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.graph_objs as go
from datetime import datetime, timedelta

try:
    from src.data_fetcher import fetch_data
    from src.utils import calculate_correlation
except ImportError:
    from data_fetcher import fetch_data
    from utils import calculate_correlation

# Use a dark Bootstrap theme (Cyborg)
app = Dash(__name__, external_stylesheets=[dbc.themes.CYBORG])

app.layout = dbc.Container([
    html.H1("Sports-Stock Correlation Dashboard", className="text-center my-4"),
    dcc.Graph(id='live-stock-chart'),
    dcc.Interval(id='interval-component', interval=60*1000, n_intervals=0),
    html.Div(id='events-table', className="mt-4"),
], fluid=True)

@app.callback(
    Output('live-stock-chart', 'figure'),
    Output('events-table', 'children'),
    Input('interval-component', 'n_intervals')
)
def update_dashboard(n):
    events, stock_prices = fetch_data()
    event_rows = []
    for event in events:
        stock_symbol = event["Related Stock"]
        stock_df = stock_prices.get(stock_symbol)
        if stock_df is not None and not stock_df.empty:
            event_time = pd.to_datetime(event["Time"])
            before_df = stock_df[stock_df["Time"] <= event_time]
            after_df = stock_df[stock_df["Time"] > event_time]
            if not before_df.empty and not after_df.empty:
                price_before = float(before_df.iloc[-1]["Price"])
                after_5m = after_df[after_df["Time"] <= event_time + timedelta(minutes=5)]
                if not after_5m.empty:
                    price_after = float(after_5m.iloc[-1]["Price"])
                    pct_change = ((price_after - price_before) / price_before) * 100 if price_before > 0 else None
                    event_rows.append({
                        "Event": event["Event"],
                        "Time": event_time.strftime("%Y-%m-%d %H:%M"),
                        "Related Stock": stock_symbol,
                        "Price Before": round(price_before, 2),
                        "Price After (5m)": round(price_after, 2),
                        "% Change": f"{pct_change:+.2f}%" if pct_change is not None else "N/A"
                    })
    events_df = pd.DataFrame(event_rows)
    if stock_prices:
        first_stock = next(iter(stock_prices))
        stock_df = stock_prices[first_stock]
        figure = {
            'data': [
                go.Scatter(
                    x=stock_df['Time'],
                    y=stock_df['Price'],
                    mode='lines+markers',
                    name=first_stock,
                    line=dict(color='#38bdf8', width=2)
                )
            ],
            'layout': go.Layout(
                title=f'Live Stock Prices: {first_stock}',
                xaxis=dict(title='Time'),
                yaxis=dict(title='Price (USD / EUR)'),
                showlegend=True,
                template='plotly_dark'
            )
        }
    else:
        figure = {
            'data': [],
            'layout': go.Layout(title='No Stock Data Available', template='plotly_dark')
        }
    corr = calculate_correlation(events_df) if not events_df.empty else None
    corr_text = (
        f"Correlation (Price Before vs Price After 5m): {corr:.3f}"
        if corr is not None and not pd.isna(corr)
        else "Correlation: Waiting for event and price data..."
    )
    if not events_df.empty:
        events_table = dbc.Card([
            dbc.CardHeader(html.H4(corr_text, className="m-0")),
            dbc.Table.from_dataframe(events_df, striped=True, bordered=True, hover=True, dark=True)
        ], className="mt-4")
    else:
        events_table = html.Div([
            dbc.Alert("No active match events detected. Make sure matches are live and your API key is set.", color="info", className="mt-4")
        ])
    return figure, events_table

if __name__ == '__main__':
    app.run(debug=True)
