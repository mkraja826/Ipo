import argparse
import json
from datetime import date
from pathlib import Path
from app.adapters.nse_archive import parse_archive

def import_archive(path: Path, day: date, candidates: list[dict]):
    if path.stat().st_size > 10_000_000:
        raise ValueError("Archive too large")
    raw = path.read_bytes()
    matches = []
    for row in candidates:
        if row.get("listing_date") != day.isoformat() or not row.get("symbol"):
            continue
        evidence = parse_archive(raw, day, row["symbol"])
        if evidence:
            matches.append({"ipo_id":row["ipo_id"], **evidence, "local_archive":path.name})
    return matches

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive",type=Path)
    parser.add_argument("day",type=date.fromisoformat)
    parser.add_argument("candidates",type=Path)
    args = parser.parse_args()
    rows = json.loads(args.candidates.read_text())["candidates"]
    print(json.dumps(import_archive(args.archive,args.day,rows),indent=2))
