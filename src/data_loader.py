from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load_price_data(path=ROOT / "data" / "stock_prices.csv"):
    prices = pd.read_csv(path, parse_dates=["date"])
    required = {"date", "ticker", "adjusted_close"}
    missing = required - set(prices.columns)
    if missing:
        raise ValueError(f"Missing price columns: {sorted(missing)}")
    if prices["adjusted_close"].isna().any() or (prices["adjusted_close"] <= 0).any():
        raise ValueError("Prices must be positive and non-null")
    return prices.sort_values(["ticker", "date"]).reset_index(drop=True)


def load_stock_metadata(path=ROOT / "data" / "stock_metadata.csv"):
    metadata = pd.read_csv(path)
    required = {"ticker", "company_name", "sector"}
    missing = required - set(metadata.columns)
    if missing:
        raise ValueError(f"Missing metadata columns: {sorted(missing)}")
    return metadata


def validate_dataset(prices, metadata):
    if set(prices["ticker"]) != set(metadata["ticker"]):
        raise ValueError("Price and metadata ticker sets must match")
    if prices.duplicated(["date", "ticker"]).any():
        raise ValueError("Price data contains duplicate date/ticker rows")
    return True
