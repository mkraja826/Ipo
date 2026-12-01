"""Compute returns from dated, verified index closes without future observations."""
from datetime import date
from decimal import Decimal

def market_returns(closes: list[tuple[date, Decimal]], as_of: date) -> dict[str, Decimal | None]:
    eligible = sorted((day, price) for day, price in closes if day < as_of)
    if len({day for day, _ in eligible}) != len(eligible):
        raise ValueError("Duplicate market date")
    if any(not price.is_finite() or price <= 0 for _, price in eligible):
        raise ValueError("Invalid index close")
    return {f"return_{n}d": (eligible[-1][1] / eligible[-n-1][1] - 1) * 100 if len(eligible) > n else None for n in (5, 20)}
