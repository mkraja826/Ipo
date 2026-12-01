import json
from pathlib import Path

def inventory(candidates):
    queue=[]
    for row in candidates:
        if row.get("board") not in ("mainboard","sme") or not row.get("listing_date") or not row.get("symbol"):
            continue
        missing=[]
        for field in ("issue_price","listing_open_price","feature_as_of"):
            if row.get(field) is None:
                missing.append(field)
        if not row.get("provenance_verified"):
            missing.append("verified_provenance")
        if missing:
            queue.append({"ipo_id":row["ipo_id"],"symbol":row["symbol"],"board":row["board"],"listing_date":row["listing_date"],"missing":missing})
    return sorted(queue,key=lambda r:(r["listing_date"],r["ipo_id"]),reverse=True)

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    queue=inventory(json.loads(args.input.read_text())["candidates"])
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(queue,indent=2))
    print("Evidence acquisition queue:",len(queue))

if __name__=="__main__":
    main()
