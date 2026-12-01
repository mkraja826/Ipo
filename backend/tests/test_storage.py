import asyncio
from sqlalchemy import select
from app.database import initialize_database
from app.models.storage import SourceSnapshot
from app.adapters.mock import MockIPOAdapter
from app.repositories.snapshots import persist_snapshot

def test_idempotent_ingestion():
    sessions = initialize_database("sqlite:///:memory:")
    observation = asyncio.run(MockIPOAdapter().fetch())
    with sessions.begin() as session:
        for _ in range(2):
            for row in observation.data:
                persist_snapshot(session, observation, row["id"], row)
    with sessions() as session:
        rows = session.scalars(select(SourceSnapshot)).all()
        assert len(rows) == 2
        assert all(row.mock for row in rows)
        assert next(row for row in rows if row.entity_id == "mock-1").payload["nii_x"] is None
