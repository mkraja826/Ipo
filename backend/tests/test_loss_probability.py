from datetime import date
from app.ml.loss_probability import benchmark_loss

def test_no_verified_history():
    assert benchmark_loss([],date(2025,1,1),date(2025,6,1))["status"]=="insufficient_eligible_records"
