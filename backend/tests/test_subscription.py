import pytest
from app.adapters.subscription import normalize_subscription

def test_subscription():
    row={"ipo_id":"a","board":"sme","observed_at":"2025-01-01T10:00:00+05:30","fetched_at":"2025-01-01T10:01:00+05:30","source":"synthetic","mock":True,"categories":{"qib":{"offered":100,"bid":250}}}
    result=normalize_subscription(row)
    assert result["qib_x"]=="2.5"
    assert result["retail_x"] is None
    assert result["mock"] and not result["verified"]
    row["categories"]["qib"]["offered"]=0
    with pytest.raises(ValueError):
        normalize_subscription(row)
