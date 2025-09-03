import time
from src.data_fetcher import fetch_data
from src.event_processor import EventProcessor

def main():
    processor = EventProcessor()
    print("==================================================")
    print("  TradeTheGame: Sports-Stock Event Poller")
    print("==================================================")
    print("Polling every 30 seconds... (Press Ctrl+C to stop)\n")
    try:
        while True:
            events, stock_prices = fetch_data()
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
            print(f"[{timestamp}] Active events: {len(events)} | Active tickers: {len(stock_prices)}")
            for event in events:
                print(f"  -> {event['Event']} | Stock: {event['Related Stock']} | Time: {event['Time']}")
            time.sleep(30)
    except KeyboardInterrupt:
        print("\nPolling stopped.")

if __name__ == "__main__":
    main()
