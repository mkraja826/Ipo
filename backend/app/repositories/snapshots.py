import hashlib
import json
from sqlalchemy.dialects.sqlite import insert
from app.models.storage import SourceSnapshot

def persist_snapshot(session, observation, entity_id: str, payload: dict):
    if not entity_id:
        raise ValueError("Missing entity identifier")
    for stamp in (observation.observed_at, observation.fetched_at):
        if stamp.utcoffset() is None:
            raise ValueError("Timezone-aware timestamps required")
    if observation.observed_at > observation.fetched_at:
        raise ValueError("Observation cannot postdate ingestion")
    encoded = json.dumps(payload, sort_keys=True, allow_nan=False, separators=(",", ":"))
    stmt = insert(SourceSnapshot).values(
        source=observation.source, entity_id=entity_id,
        observed_at=observation.observed_at, fetched_at=observation.fetched_at,
        payload_hash=hashlib.sha256(encoded.encode()).hexdigest(),
        payload=payload, mock=observation.mock, stale=observation.stale
    ).on_conflict_do_nothing(index_elements=["source", "entity_id", "observed_at", "payload_hash"])
    session.execute(stmt)
