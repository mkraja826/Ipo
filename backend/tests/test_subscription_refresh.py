import asyncio
from datetime import datetime
from app.jobs.subscription_refresh import refresh_subscriptions

def test_refresh():
    row={"ipo_id":"a","board":"sme","open_date":"2025-01-01","close_date":"2025-01-03"}
    async def unavailable(row):
        raise OSError("Unavailable")
    result=asyncio.run(refresh_subscriptions(None,[row,row|{"ipo_id":"b","close_date":"2025-01-01"}],unavailable,datetime.fromisoformat("2025-01-02T12:00:00+05:30")))
    assert result=={"stored":0,"skipped":1,"failures":[{"ipo_id":"a","error_type":"OSError"}]}
