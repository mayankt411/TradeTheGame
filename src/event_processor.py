import pandas as pd

class EventProcessor:
    def __init__(self):
        self.events_list = []
    
    def record_event(self, event_description, timestamp, related_stock, price_before, price_after):
        event_time = pd.to_datetime(timestamp)
        price_change = ((price_after - price_before) / price_before) * 100 if price_before and price_before > 0 else None
        
        new_event = {
            "Event": event_description,
            "Time": event_time,
            "Related Stock": related_stock,
            "Price Before": price_before,
            "Price After (5m)": price_after,
            "% Change": price_change
        }
        self.events_list.append(new_event)
    
    def get_events(self):
        if not self.events_list:
            return pd.DataFrame(columns=["Event", "Time", "Related Stock", "Price Before", "Price After (5m)", "% Change"])
        return pd.DataFrame(self.events_list)

    def calculate_correlations(self):
        events_df = self.get_events()
        if len(events_df) < 2:
            return None, None
        
        event_counts = events_df.groupby(events_df['Time'].dt.floor('min')).size()
        price_changes = events_df['Price After (5m)'].pct_change().dropna()
        
        pearson_corr = event_counts.corr(price_changes)
        spearman_corr = event_counts.corr(price_changes.rank())
        
        return pearson_corr, spearman_corr
