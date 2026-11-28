import pandas as pd
import pytest
from src.stock_analysis import calculate_stock_metrics
from src.portfolio_strategy import build_portfolio
from src.calculations import summarize_portfolios
from src.validation import validate_investment, validate_allocation


def sample():
    prices = pd.DataFrame({"date": pd.date_range("2025-01-01", periods=3).tolist() * 4,
        "ticker": sum(([t] * 3 for t in ["AAA", "BBB", "CCC", "DDD"]), []),
        "adjusted_close": [100, 110, 120, 100, 105, 110, 100, 90, 80, 100, 102, 104]})
    metadata = pd.DataFrame({"ticker": ["AAA", "BBB", "CCC", "DDD"], "company_name": ["A", "B", "C", "D"], "sector": ["Tech", "Health", "Consumer", "Finance"]})
    return prices, metadata


def test_return_and_portfolio_requirements():
    metrics = calculate_stock_metrics(*sample())
    assert metrics.loc[metrics.ticker == "AAA", "historical_return"].iloc[0] == pytest.approx(.2)
    portfolio = build_portfolio(metrics, "Balanced")
    validate_allocation(portfolio)
    assert len(portfolio) == 4 and portfolio.allocation.sum() == pytest.approx(1)
    summary = summarize_portfolios(portfolio, 10000)
    assert summary["decline_loss"] == 1000 and summary["decline_remaining"] == 9000


@pytest.mark.parametrize("bad", ["", "abc", 0, -10])
def test_invalid_investment(bad):
    with pytest.raises(ValueError):
        validate_investment(bad)
