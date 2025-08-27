import pandas as pd
def calculate_correlation(events_df):
    if len(events_df) < 2:
        return None
    return events_df['Price Before'].corr(events_df['Price After (5m)'])

def format_event_data(event_description, timestamp, stock_symbol, price_before, price_after):
    """Format event data into a dictionary."""
    return {
        'Event': event_description,
        'Time': timestamp,
        'Related Stock': stock_symbol,
        'Price Before': price_before,
        'Price After (5m)': price_after,
        '% Change': ((price_after - price_before) / price_before) * 100 if price_before else None
    }