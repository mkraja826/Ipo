from app.jobs.evidence_inventory import inventory

def test_inventory():
    row={"ipo_id":"a","board":"sme","symbol":"ABC","listing_date":"2025-01-01"}
    result=inventory([row,row|{"board":"sse"}])
    assert len(result)==1
    assert "issue_price" in result[0]["missing"]
    assert "verified_provenance" in result[0]["missing"]
