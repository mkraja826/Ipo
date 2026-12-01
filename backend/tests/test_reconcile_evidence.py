from hashlib import sha256
import pytest
from app.jobs.reconcile_evidence import reconcile

def test_reconcile(tmp_path):
    data=b"synthetic test document"
    digest=sha256(data).hexdigest()
    path=tmp_path/digest
    path.write_bytes(data)
    candidate={"ipo_id":"a","symbol":"ABC","listing_date":"2025-01-02"}
    common={"ipo_id":"a","symbol":"ABC","source_url":"https://www.nseindia.com/test","sha256":digest}
    issue=common|{"price_type":"issue_price","date":"2025-01-01","value":100}
    opening=common|{"price_type":"listing_open_price","date":"2025-01-02","value":120}
    result=reconcile(candidate,issue,opening,tmp_path)
    assert float(result["actual_listing_gain_pct"])==20
    assert result["provenance_verified"] is False
    path.write_bytes(b"changed")
    with pytest.raises(ValueError,match="hash mismatch"):
        reconcile(candidate,issue,opening,tmp_path)
