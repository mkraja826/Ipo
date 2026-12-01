from app.adapters.ipo_list import normalize_candidate
from app.ml.eligibility import eligibility

def test_candidate_not_training_target():
    row = normalize_candidate({"slug":"example","board":"SME","listing_gain_percent":"30"})
    assert row["board"] == "sme"
    assert row["reported_listing_gain"] == "30"
    assert row["listing_open_price"] is None
    assert "unverified_provenance" in eligibility(row)
