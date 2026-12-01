import asyncio
import httpx
from app.jobs.bse_history_probe import probe

def test_streamed_archive():
    raw=b"TradDt,TckrSymb,FinInstrmId,ISIN,OpnPric\n2025-01-02,TEST,123,INE000000000,110\n"
    transport=httpx.MockTransport(lambda request:httpx.Response(200,content=raw))
    rows=[{"ipo_id":"test","board":"mainboard","symbol":"TEST","listing_date":"2025-01-02"}]
    result=asyncio.run(probe(rows,transport=transport))
    assert not result["failures"]
    assert len(result["matches"])==1
    assert result["matches"][0]["opening_price"]=="110"
    assert not result["matches"][0]["provenance_verified"]
