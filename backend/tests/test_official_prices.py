import pytest
from app.adapters.official_prices import enrich

def test_enrichment_preserves_unverified_status():
    candidate = {"symbol":"EXAMPLE","listing_date":"2025-01-01"}
    evidence = {**candidate,"issue_price":100,"listing_open_price":125,"price_type":"listing_open",
                "issue_price_source":"https://www.nseindia.com/example",
                "opening_price_source":"https://www.nseindia.com/example"}
    row = enrich(candidate,evidence)
    assert float(row["actual_listing_gain_pct"]) == 25
    assert row["provenance_verified"] is False
    with pytest.raises(ValueError):
        enrich(candidate,{**evidence,"price_type":"closing"})
    with pytest.raises(ValueError):
        enrich(candidate,{**evidence,"symbol":"OTHER"})
