"""Refresh the reproducible CSV snapshot from yfinance when explicitly requested."""
from pathlib import Path
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]
TICKERS = "AAPL MSFT NVDA JNJ UNH PFE KO PG WMT JPM V BAC".split()


def main():
    end = pd.Timestamp.utcnow().normalize()
    start = end - pd.Timedelta(days=370)
    raw = yf.download(TICKERS, start=start.date(), end=end.date(), auto_adjust=False, progress=False)
    close = raw["Adj Close"]
    prices = close.reset_index().melt(id_vars="Date", var_name="ticker", value_name="adjusted_close").rename(columns={"Date": "date"}).dropna()
    prices.to_csv(ROOT / "data" / "stock_prices.csv", index=False)
    metadata = pd.read_csv(ROOT / "data" / "stock_metadata.csv")
    metadata["data_start"] = prices.date.min()
    metadata["data_end"] = prices.date.max()
    metadata.to_csv(ROOT / "data" / "stock_metadata.csv", index=False)


if __name__ == "__main__":
    main()
