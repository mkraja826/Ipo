from datetime import date, timedelta
from decimal import Decimal
from app.adapters.market import market_returns

def test_future_prices_excluded():
    start = date(2025, 1, 1)
    closes = [(start + timedelta(days=i), Decimal(100+i)) for i in range(22)]
    result = market_returns(closes, start + timedelta(days=21))
    assert result["return_20d"] == Decimal(20)
    assert result["return_5d"] == (Decimal(120)/Decimal(115)-1)*100

def test_insufficient_history():
    assert market_returns([], date(2025, 1, 1)) == {"return_5d": None, "return_20d": None}
