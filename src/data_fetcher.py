import os
import requests
import yfinance as yf
import pandas as pd

try:
    from src.club_stock_mapping import CLUB_STOCK_MAPPING
except ImportError:
    from club_stock_mapping import CLUB_STOCK_MAPPING

API_FOOTBALL_URL = "https://v3.football.api-sports.io/fixtures?live=all"
API_KEY = os.getenv("API_FOOTBALL_KEY", "your_api_key_here")

def fetch_live_events():
    headers = {
        'x-apisports-key': API_KEY
    }
    try:
        response = requests.get(API_FOOTBALL_URL, headers=headers, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error fetching live events: {response.status_code}")
            return None
    except Exception as e:
        print(f"Request failed: {e}")
        return None

def fetch_stock_price(symbol):
    try:
        stock_data = yf.download(symbol, period='1d', interval='1m', progress=False)
        if not stock_data.empty:
            stock_data = stock_data.reset_index()
            # Handle MultiIndex columns if yfinance returns them
            if isinstance(stock_data.columns, pd.MultiIndex):
                stock_data.columns = [col[0] for col in stock_data.columns]
            stock_data = stock_data.rename(columns={"Datetime": "Time", "Close": "Price"})
            return stock_data[["Time", "Price"]]
        else:
            print(f"No stock data found for {symbol}")
            return pd.DataFrame(columns=["Time", "Price"])
    except Exception as e:
        print(f"Error fetching stock price for {symbol}: {e}")
        return pd.DataFrame(columns=["Time", "Price"])

def fetch_data():
    live_events = fetch_live_events()
    stock_prices = {}
    events = []
    if live_events and "response" in live_events:
        for event in live_events['response']:
            try:
                home_team = event['teams']['home']['name']
                away_team = event['teams']['away']['name']
                event_time = event['fixture']['date']
                status = event['fixture']['status']['short']
                # Only process live matches (1st or 2nd half)
                if status in ("1H", "2H"):
                    for team in [home_team, away_team]:
                        stock_symbol = CLUB_STOCK_MAPPING.get(team)
                        if stock_symbol:
                            if stock_symbol not in stock_prices:
                                stock_prices[stock_symbol] = fetch_stock_price(stock_symbol)
                            events.append({
                                "Event": f"{team} match live",
                                "Time": event_time,
                                "Related Stock": stock_symbol
                            })
            except Exception as e:
                print("Error processing event:", e)
    return events, stock_prices
