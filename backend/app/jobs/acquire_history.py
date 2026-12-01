import asyncio
import json
from pathlib import Path
from app.adapters.ipo_list import adapter, normalize_candidate
from app.adapters.base import CachedAdapter

async def acquire(path: Path):
    observation = await CachedAdapter(adapter()).fetch()
    rows = [normalize_candidate(row) for row in observation.data if row.get("slug")]
    ids = [row["ipo_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate source identifier")
    payload = {"fetched_at": observation.fetched_at.isoformat(), "stale": observation.stale, "candidates": rows}
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    temporary.replace(path)
    return len(rows)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(asyncio.run(acquire(args.output)))
