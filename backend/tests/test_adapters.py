import asyncio
from pathlib import Path
from app.adapters.base import CachedAdapter
from app.adapters.mock import MockIPOAdapter
from app.adapters.historical import load_history

def test_mock():
    async def run():
        adapter = CachedAdapter(MockIPOAdapter())
        first = await adapter.fetch()
        assert first.mock and not first.stale
        assert first.data[0]["nii_x"] is None
        assert await adapter.fetch() is first
    asyncio.run(run())

def test_seed():
    seed = Path(__file__).resolve().parents[2] / "data/historical_ipo_seed.csv"
    assert load_history(seed) == []
