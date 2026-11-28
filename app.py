import streamlit as st
from src.data_loader import load_price_data, load_stock_metadata, validate_dataset
from src.stock_analysis import calculate_stock_metrics
from src.portfolio_strategy import build_portfolio
from src.calculations import summarize_portfolios
from src.validation import validate_allocation, validate_investment

st.set_page_config(page_title="SmartMoney", layout="wide")
st.title("SmartMoney: Stock Portfolio Suggestion Engine")
st.write("An educational tool for exploring historical stock data and portfolio allocation.")
st.warning("Educational only — this app does not provide financial advice or execute trades.")

with st.sidebar:
    amount = st.text_input("Investment amount", "10000")
    risk = st.selectbox("Risk profile", ["Conservative", "Balanced", "Growth"])
    analyze = st.button("Analyze")

if analyze:
    try:
        investment = validate_investment(amount)
        prices, metadata = load_price_data(), load_stock_metadata()
        validate_dataset(prices, metadata)
        metrics = calculate_stock_metrics(prices, metadata)
        portfolio = build_portfolio(metrics, risk)
        validate_allocation(portfolio)
        portfolio["dollar_allocation"] = portfolio["allocation"] * investment
        summary = summarize_portfolios(portfolio, investment)
        st.subheader("Stock analysis")
        st.dataframe(portfolio[["ticker", "company_name", "sector", "initial_price", "final_price", "historical_return", "annualized_volatility", "profile_score"]], hide_index=True)
        st.subheader("Recommended portfolio")
        st.dataframe(portfolio[["ticker", "company_name", "sector", "historical_return", "annualized_volatility", "profile_score", "allocation", "dollar_allocation", "selection_explanation"]], hide_index=True)
        c1, c2, c3 = st.columns(3)
        c1.metric("Suggested return", f"{summary['suggested_return']:.2%}")
        c2.metric("Equal-weight return", f"{summary['equal_return']:.2%}")
        c3.metric("Suggested final value", f"${summary['suggested_final']:,.2f}")
        st.write(f"Equal-weight final value: ${summary['equal_final']:,.2f}; difference: ${summary['difference']:,.2f}.")
        st.subheader("10% decline scenario")
        st.write(f"Estimated loss: ${summary['decline_loss']:,.2f}; remaining value: ${summary['decline_remaining']:,.2f}.")
    except (ValueError, OSError) as exc:
        st.error(str(exc))

st.subheader("Limitations")
st.write("Historical returns do not predict future performance. One year of data is limited; volatility is only an estimate of risk; taxes, fees, and slippage are excluded; allocations assume fractional dollars; this is not financial advice.")
