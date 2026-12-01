from datetime import date
from app.ml.backtest import benchmark

def test_insufficient_history():
    assert benchmark([],date(2025,1,1),date(2025,6,1))=={"status":"insufficient_eligible_records","eligible":0,"minimum":150}
