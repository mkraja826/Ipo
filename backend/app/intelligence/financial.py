from math import isfinite

def ratio(numerator, denominator):
    if numerator is None or denominator is None:
        return None
    if not isfinite(numerator) or not isfinite(denominator):
        raise ValueError("Non-finite financial value")
    return numerator / denominator if denominator > 0 else None

def financial_features(current: dict, prior: dict) -> dict:
    growth = ratio(current.get("revenue"), prior.get("revenue"))
    return {
        "revenue_growth_pct": (growth - 1)*100 if growth is not None else None,
        "pat_margin": ratio(current.get("pat"), current.get("revenue")),
        "ebitda_margin": ratio(current.get("ebitda"), current.get("revenue")),
        "debt_equity": ratio(current.get("debt"), current.get("equity")),
        "cashflow_pat": ratio(current.get("operating_cashflow"), current.get("pat")),
        "ronw": current.get("ronw"),
    }
