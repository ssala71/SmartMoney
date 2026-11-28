import numpy as np
import pandas as pd


def _normalize(values):
    low, high = values.min(), values.max()
    if high == low:
        return pd.Series(0.5, index=values.index)
    return (values - low) / (high - low)


def calculate_stock_metrics(prices, metadata):
    rows = []
    for ticker, group in prices.groupby("ticker"):
        group = group.sort_values("date")
        series = group["adjusted_close"]
        daily = series.pct_change().dropna()
        rows.append({"ticker": ticker, "initial_price": series.iloc[0],
                     "final_price": series.iloc[-1],
                     "historical_return": series.iloc[-1] / series.iloc[0] - 1,
                     "annualized_volatility": daily.std(ddof=1) * np.sqrt(252) if len(daily) > 1 else 0.0})
    result = pd.DataFrame(rows).merge(metadata, on="ticker", how="left")
    result["normalized_return"] = _normalize(result["historical_return"])
    result["normalized_volatility"] = _normalize(result["annualized_volatility"])
    result["stability_score"] = 1 - result["normalized_volatility"]
    return result
