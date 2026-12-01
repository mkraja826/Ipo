import asyncio
import httpx
import pytest
from app.adapters.evidence_download import download_evidence

def test_download(tmp_path):
    transport=httpx.MockTransport(lambda request:httpx.Response(200,headers={"content-type":"application/pdf"},content=b"%PDF-test"))
    result=asyncio.run(download_evidence("https://www.nseindia.com/test.pdf",tmp_path,transport=transport))
    assert (tmp_path/result["sha256"]).read_bytes()==b"%PDF-test"
    assert result["verified"] is False

def test_disallowed_source(tmp_path):
    with pytest.raises(ValueError):
        asyncio.run(download_evidence("https://example.com/test.pdf",tmp_path))
