from datetime import date
import pytest
from app.ml.eligibility import eligibility, completeness
from app.ml.split import chronological_split

def test_mock_and_unverified_rejected():
    assert "mock_record" in eligibility({"mock": True})
    assert "unverified_provenance" in eligibility({})

def test_lookahead():
    assert "lookahead" in eligibility({"listing_date": "2025-01-02", "feature_as_of": "2025-01-02"})

def test_null_not_zero():
    assert completeness([{"x": 0}, {"x": None}], ["x"])["x"]["present"] == 1

def test_chronological_boundary():
    rows = [{"ipo_id": str(i), "listing_date": d} for i,d in enumerate(["2025-01-01","2025-01-02","2025-01-02"])]
    train, test = chronological_split(rows, date(2025,1,2))
    assert len(train) == 1 and len(test) == 2
    with pytest.raises(ValueError):
        chronological_split(rows + rows, date(2025,1,2))
