import pandas as pd

WEIGHTS = {"Conservative": (0.35, 0.65), "Balanced": (0.50, 0.50), "Growth": (0.75, 0.25)}


def build_portfolio(metrics, risk_profile):
    if risk_profile not in WEIGHTS:
        raise ValueError("Unknown risk profile")
    return_weight, stability_weight = WEIGHTS[risk_profile]
    result = metrics.copy()
    result["profile_score"] = return_weight * result["normalized_return"] + stability_weight * result["stability_score"]
    selected = result.sort_values(["sector", "profile_score", "ticker"], ascending=[True, False, True]).groupby("sector", sort=True).head(1).copy()
    if risk_profile == "Conservative":
        selected = selected.sort_values(["annualized_volatility", "ticker"])
        allocation = [0.35, 0.30, 0.20, 0.15]
    elif risk_profile == "Growth":
        selected = selected.sort_values(["historical_return", "ticker"], ascending=[False, True])
        allocation = [0.40, 0.30, 0.20, 0.10]
    else:
        selected = selected.sort_values("ticker")
        allocation = [0.25] * len(selected)
    selected["allocation"] = allocation
    selected["selection_explanation"] = selected.apply(lambda r: f"Highest {risk_profile.lower()} profile score in {r['sector']}.", axis=1)
    return selected.reset_index(drop=True)
