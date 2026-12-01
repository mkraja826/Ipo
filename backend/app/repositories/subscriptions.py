from datetime import datetime,timezone
from sqlalchemy import select
from app.adapters.base import Observation
from app.adapters.subscription import normalize_subscription
from app.models.storage import SourceSnapshot
from app.repositories.snapshots import persist_snapshot

def store_subscription(session,row):
    payload=normalize_subscription(row)
    observed=datetime.fromisoformat(payload["observed_at"]).astimezone(timezone.utc)
    fetched=datetime.fromisoformat(payload["fetched_at"]).astimezone(timezone.utc)
    observation=Observation(data=payload,source="subscription:"+payload["source"],observed_at=observed,fetched_at=fetched,mock=payload["mock"])
    persist_snapshot(session,observation,payload["ipo_id"],payload)

def subscription_history(session,ipo_id,as_of,*,include_mock=False):
    if as_of.utcoffset() is None:
        raise ValueError("Timezone required")
    cutoff=as_of.astimezone(timezone.utc).replace(tzinfo=None)
    stmt=select(SourceSnapshot).where(SourceSnapshot.entity_id==ipo_id,SourceSnapshot.source.startswith("subscription:"),SourceSnapshot.observed_at<=cutoff,SourceSnapshot.fetched_at<=cutoff,SourceSnapshot.stale.is_(False))
    if not include_mock:
        stmt=stmt.where(SourceSnapshot.mock.is_(False))
    stmt=stmt.order_by(SourceSnapshot.observed_at,SourceSnapshot.fetched_at,SourceSnapshot.id)
    return [r.payload for r in session.scalars(stmt)]
