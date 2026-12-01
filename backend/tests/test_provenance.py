from app.ml.provenance import feature_evidence_errors

def test_future_evidence():
    row={"feature_as_of":"2025-01-02T12:00:00+05:30","qib_x":12,"feature_evidence":{"qib_x":{"source_url":"https://example.org/report","published_at":"2025-01-03T12:00:00+05:30","value":12,"verified":True,"sha256":"a"*64}}}
    assert feature_evidence_errors(row,["qib_x"])==["qib_x:invalid_evidence"]
    row["feature_evidence"]["qib_x"]["published_at"]="2025-01-01T12:00:00+05:30"
    assert feature_evidence_errors(row,["qib_x"])==[]
