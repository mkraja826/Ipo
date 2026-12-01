from collections import Counter

def audit(rows):
    return {"candidate_count":len(rows),
            "raw_boards":dict(Counter(r.get("raw_board") or "unknown" for r in rows)),
            "boards":dict(Counter(r.get("board") or "unknown" for r in rows)),
            "reported_gain_count":sum(r.get("reported_listing_gain") is not None for r in rows),
            "missing_symbol":sum(not r.get("symbol") for r in rows),
            "missing_listing_date":sum(not r.get("listing_date") for r in rows),
            "verified_training_count":0}

if __name__ == "__main__":
    import json,sys
    with open(sys.argv[1],encoding="utf-8") as f:
        print(json.dumps(audit(json.load(f)["candidates"]),indent=2))
