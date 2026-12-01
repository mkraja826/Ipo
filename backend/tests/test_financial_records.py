import pytest
from app.adapters.financial_records import normalize_financial_records

def test_normalization():
    row={"ipo_id":"a","field":"pat","unit":"crore","value":"-2.5","period_start":"2024-04-01","period_end":"2025-03-31","published_date":"2025-05-01","basis":"consolidated","sha256":"a"*64,"page":10}
    result=normalize_financial_records([row])[0]
    assert result["value_inr"]=="-25000000.0"
    assert result["verified"] is False
    with pytest.raises(ValueError,match="Duplicate"):
        normalize_financial_records([row,row])
