def portfolio_return(portfolio, weights=None):
    weights = portfolio["allocation"] if weights is None else weights
    return float((portfolio["historical_return"] * weights).sum())


def summarize_portfolios(portfolio, investment):
    suggested = portfolio_return(portfolio)
    equal = portfolio_return(portfolio, [0.25] * len(portfolio))
    return {"suggested_return": suggested, "equal_return": equal,
            "suggested_final": investment * (1 + suggested),
            "equal_final": investment * (1 + equal),
            "difference": investment * (1 + suggested) - investment * (1 + equal),
            "decline_loss": investment * 0.10, "decline_remaining": investment * 0.90}
