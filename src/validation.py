def validate_investment(amount):
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        raise ValueError("Investment amount must be numeric")
    if amount <= 0:
        raise ValueError("Investment amount must be greater than zero")
    return amount


def validate_allocation(portfolio):
    if len(portfolio) != 4:
        raise ValueError("Portfolio must contain exactly four stocks")
    if abs(float(portfolio["allocation"].sum()) - 1) > 1e-9:
        raise ValueError("Allocations must total 100%")
    return True
