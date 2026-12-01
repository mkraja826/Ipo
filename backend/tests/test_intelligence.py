from datetime import datetime, timezone, timedelta
from app.intelligence.demand import demand_features
from app.intelligence.financial import financial_features
from app.intelligence.valuation import relative_pe
from app.intelligence.risk import factual_flags

def test_demand_excludes_late_ingestion():
    now = datetime.now(timezone.utc)
    rows = [{"observed_at": now, "fetched_at": now, "qib": 2}, {"observed_at": now, "fetched_at": now+timedelta(days=1), "qib": 99}]
    assert demand_features(rows, now)["qib_x"] == 2
    assert demand_features(rows, now)["retail_x"] is None

def test_financial_missing():
    assert financial_features({"revenue": 100, "pat": -5}, {})["pat_margin"] == -0.05
    assert financial_features({}, {})["debt_equity"] is None

def test_valuation():
    assert relative_pe(30, [10,20,None,-1])["pe_premium_pct"] == 100
    assert relative_pe(-1, [10])["pe_premium_pct"] is None

def test_risk_unknown():
    assert factual_flags({}, {})["negative_pat"] is None
    assert factual_flags({"pat": 5,"operating_cashflow": -1}, {})["positive_pat_negative_cashflow"] is True
