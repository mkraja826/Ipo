import asyncio
from datetime import datetime,timedelta,timezone
from unittest.mock import MagicMock,patch
from app.jobs.subscription_refresh import refresh_subscriptions

def test_fresh_download():
    now=datetime(2025,1,2,5,tzinfo=timezone.utc)
    received=now+timedelta(seconds=3)
    row={"ipo_id":"x","board":"mainboard","open_date":"2025-01-02","close_date":"2025-01-03"}
    async def adapter(row):
        return {**row,"observed_at":now.isoformat(),"fetched_at":received.isoformat()}
    sessions=MagicMock()
    with patch("app.jobs.subscription_refresh.store_subscription") as store:
        report=asyncio.run(refresh_subscriptions(sessions,[row],adapter,now,clock=lambda:received))
        assert report["stored"]==1
        store.assert_called_once()
        report=asyncio.run(refresh_subscriptions(sessions,[row],adapter,now,clock=lambda:now))
        assert report["stored"]==0 and report["failures"]
