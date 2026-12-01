import argparse
import json
from pathlib import Path
from decimal import Decimal

def build_queue(catalog, matches):
    by_id = {}
    for row in catalog:
        key = row["ipo_id"]
        if key in by_id:
            raise ValueError("Duplicate catalog identity")
        by_id[key] = row
    queue = []
    seen = set()
    for match in matches:
        key = match["ipo_id"]
        row = by_id.get(key)
        if not row or key in seen:
            raise ValueError("Unknown or duplicate match identity")
        if any(row.get(k) != match.get(k) for k in ("symbol", "listing_date")):
            raise ValueError("Identity mismatch")
        price = Decimal(str(match["opening_price"]))
        if not price.is_finite() or price <= 0:
            raise ValueError("Invalid opening price")
        seen.add(key)
        queue.append({
            "ipo_id": key, "name": row.get("name"), "board": row.get("board"),
            "symbol": row["symbol"], "listing_date": row["listing_date"],
            "isin": match.get("isin"), "security_code": match.get("security_code"),
            "opening_evidence": match, "final_issue_price": None,
            "required_evidence": ["official listing notice or final prospectus",
                                  "confirmed IPO identity", "explicit final issue price"],
            "provenance_verified": False,
        })
    return sorted(queue, key=lambda r: (r["listing_date"], r["ipo_id"]), reverse=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("catalog")
    parser.add_argument("matches")
    parser.add_argument("output")
    args = parser.parse_args()
    catalog = json.loads(Path(args.catalog).read_text())
    matches = json.loads(Path(args.matches).read_text())
    queue = build_queue(catalog["candidates"], matches["matches"])
    Path(args.output).write_text(json.dumps(queue, indent=2), encoding="utf-8")
    print("Pending final issue price reviews:", len(queue))

if __name__ == "__main__":
    main()
