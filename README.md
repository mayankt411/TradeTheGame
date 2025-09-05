# TradeTheGame

> Correlating live football match events with intraday stock price movements — because markets watch the game too.

---

## Overview

Football isn't just played on the pitch — it moves markets. When Manchester United score a late winner or Borussia Dortmund concede a red card, the intraday price of their listed equities often reacts within minutes. **TradeTheGame** is a real-time data pipeline and dashboard that tests this hypothesis by correlating live football match events (goals, red cards, substitutions) sourced from the API-Football REST API with 1-minute intraday stock price ticks fetched from Yahoo Finance via `yfinance`.

This is an interesting signal for a data science audience because it sits at the intersection of sentiment analysis, event-driven finance, and sports analytics — where high-frequency structured events (kickoff, goal, injury time) act as near-instantaneous, public sentiment shocks that can be formally tested against efficient market pricing responses.

---

## Features

- Fetches **live football match events** (goals, red cards, substitutions) using the [API-Football v3](https://api-sports.io/) REST API, filtered to active 1st-half or 2nd-half fixtures only.
- Retrieves **1-minute intraday stock price ticks** via `yfinance` (`period='1d'`, `interval='1m'`) for all clubs/brands mapped to listed tickers.
- Maps clubs to their publicly listed parent companies and sports-brand sponsors (see `src/club_stock_mapping.py`):
  - Manchester United → `MANU` (NYSE)
  - Juventus → `JUVE.MI` (Borsa Italiana)
  - Borussia Dortmund → `BVB.DE` (Frankfurt)
  - Adidas → `ADS.DE`, Nike → `NKE`, Puma → `PUM.DE`
- Records the **price before and 5 minutes after each match event** and computes percentage changes.
- Calculates both **Pearson and Spearman correlations** between event-frequency time series and price-change series.
- Live **Plotly/Dash dashboard** auto-refreshes every 60 seconds, displaying an interactive dark-themed intraday chart and a scrollable events-correlation table.

---

## Tech Stack

Actual imports found in the codebase:

| Module | Source File | Purpose |
|---|---|---|
| `requests` | `data_fetcher.py` | HTTP calls to API-Football v3 endpoint |
| `yfinance` | `data_fetcher.py` | 1-minute intraday stock price download |
| `pandas` | `data_fetcher.py`, `event_processor.py`, `utils.py`, `dashboard.py` | DataFrames for event records and price series |
| `dash` + `dash_bootstrap_components` | `dashboard.py` | Web dashboard framework with Cyborg dark theme |
| `plotly.graph_objs` | `dashboard.py` | Interactive dark-themed Scatter line charts |
| `datetime` / `timedelta` | `event_processor.py`, `dashboard.py` | Timestamp parsing and 5-minute window slicing |

> **Note**: `streamlit` and `matplotlib` were in the original requirements but are **not** imported in the core application — the dashboard uses **Dash** (`dash`, `dash_bootstrap_components`) and **Plotly** exclusively.

---

## Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/mayankt411/TradeTheGame.git
cd TradeTheGame
```

### 2. Create & Activate a Virtual Environment

```bash
python -m venv .venv

# Windows (PowerShell):
.venv\Scripts\Activate.ps1

# Linux / macOS:
# source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Your API Key (Optional)

Set your API-Football key as an environment variable or update `src/data_fetcher.py`:

```bash
# Windows (PowerShell):
$env:API_FOOTBALL_KEY="your_api_football_key_here"

# Linux / macOS:
# export API_FOOTBALL_KEY="your_api_football_key_here"
```

You can get a free key at [api-sports.io](https://www.api-sports.io/).

---

## Usage

### Option A: Launch the Interactive Dashboard

```bash
python src/dashboard.py
```

Open `http://127.0.0.1:8050` in your browser. The dashboard will:

1. Fetch live football fixtures and filter for active matches (1H/2H status).
2. Pull the latest 1-minute intraday price candles for any mapped club/brand stock.
3. Display an **interactive Plotly dark-theme line chart** of the stock's intraday price timeline.
4. Render a **live event-correlation table** showing each match event alongside price before, price 5 minutes after, and percentage change.
5. Display a **Pearson correlation score** between event frequency and price changes in the card header.

The dashboard auto-refreshes every **60 seconds** via a `dcc.Interval` component.

### Option B: Run the Console Event Poller

```bash
python main.py
```

This starts a polling loop that fetches live match events and stock prices every **30 seconds**, logs detected events, and tracks active tickers.

---

## Sample Output

### Intraday Stock Price Reaction to Match Events

The chart below shows a simulated MANU intraday price series during a 90-minute match, annotated with key in-game events and their immediate price reactions:

![Sports Stock Correlation Chart](images/sports_stock_correlation_sample.png)

---

### Live Event-Correlation Table

The dashboard renders a Dash Bootstrap table mapping each detected live match event to its associated stock's price before and 5 minutes after:

![Event Correlation Table](images/event_correlation_table.png)

> **Note**: Sample outputs above are generated from a simulated match scenario. Live data requires a valid API-Football key and actively running fixtures.

---

## Project Structure

```
TradeTheGame/
├── src/
│   ├── club_stock_mapping.py   # Club → ticker symbol lookup dictionary
│   ├── data_fetcher.py         # API-Football and yfinance data fetch functions
│   ├── event_processor.py      # EventProcessor class: records events, computes correlations
│   ├── dashboard.py            # Plotly Dash web dashboard with live callbacks
│   └── utils.py                # Correlation helper and event formatter utilities
├── images/
│   ├── sports_stock_correlation_sample.png
│   └── event_correlation_table.png
├── main.py                     # Console event poller (30-second refresh loop)
├── requirements.txt            # Python dependencies
├── .gitignore                  # Excludes .venv, __pycache__, .env
├── LICENSE                     # MIT License
└── README.md                   # Project documentation
```

---

## Future Improvements

- Add more clubs with listed parent equities (Ajax → `AJAX.AS`, Galatasaray → `GSRAY.IS`).
- Implement a proper event-study framework: measure abnormal returns over a [-5min, +15min] event window vs. expected returns from a market model.
- Store historical event-price records in SQLite for backtesting statistical significance.
- Add a configurable league filter (Premier League, Serie A, Bundesliga) in the dashboard sidebar.

---

## License

This project is licensed under the [MIT License](LICENSE).
