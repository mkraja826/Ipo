import pytest
from app.jobs.issue_price_queue import build_queue

def test_queue():
    row = dict(ipo_id="a", symbol="ABC", listing_date="2026-01-01", board="sme")
    match = dict(row, opening_price="110", isin="TEST")
    result = build_queue([row], [match])
    assert result[0]["final_issue_price"] is None
    assert result[0]["provenance_verified"] is False
    with pytest.raises(ValueError):
        build_queue([row], [dict(match, symbol="WRONG")])
    with pytest.raises(ValueError):
        build_queue([row], [match, match])
