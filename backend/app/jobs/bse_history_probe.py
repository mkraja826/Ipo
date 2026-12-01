import asyncio,csv,io,json,hashlib,traceback
from datetime import date
from decimal import Decimal
from pathlib import Path
import httpx

async def probe(candidates,transport=None,max_dates=10):
    if not 1<=max_dates<=150: raise ValueError('Invalid date limit')
    groups={}
    for row in candidates:
        if row.get("board") in ("mainboard","sme") and row.get("listing_date") and row.get("symbol"):
            day=date.fromisoformat(row["listing_date"])
            if day<date.today():
                groups.setdefault(day,[]).append(row)
    matches=[]
    failures=[]
    async with httpx.AsyncClient(timeout=25,follow_redirects=False,transport=transport) as client:
        for day in sorted(groups,reverse=True)[:max_dates]:
            url=f"https://www.bseindia.com/download/BhavCopy/Equity/BhavCopy_BSE_CM_0_0_0_{day:%Y%m%d}_F_0000.CSV"
            try:
                raw=bytearray()
                async with client.stream("GET",url) as response:
                    response.raise_for_status()
                    async for chunk in response.aiter_bytes():
                        raw.extend(chunk)
                        if len(raw)>10000000: raise ValueError("Size limit")
                reader=csv.DictReader(io.StringIO(bytes(raw).decode("utf-8-sig")))
                if not {"TradDt","TckrSymb","FinInstrmId","ISIN","OpnPric"}.issubset(reader.fieldnames or []):
                    raise ValueError("Invalid schema")
                rows=list(reader)
                if not rows or any(r["TradDt"]!=day.isoformat() for r in rows):
                    raise ValueError("Wrong trading date")
                for candidate in groups[day]:
                    found=[r for r in rows if r["TckrSymb"]==candidate["symbol"]]
                    if len(found)!=1: continue
                    r=found[0]
                    if not r.get("OpnPric"): continue
                    price=Decimal(str(r["OpnPric"]))
                    if not price.is_finite() or price<=0: continue
                    matches.append({"ipo_id":candidate["ipo_id"],"symbol":r["TckrSymb"],"isin":r["ISIN"],"security_code":r["FinInstrmId"],"listing_date":day.isoformat(),"opening_price":str(price),"source_url":url,"sha256":hashlib.sha256(bytes(raw)).hexdigest(),"provenance_verified":False})
            except Exception as exc:
                failures.append({"date":day.isoformat(),"error":type(exc).__name__,"detail":str(exc)[:300]})
                traceback.print_exc()
    return {"matches":matches,"failures":failures}

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("catalog")
    parser.add_argument("--max-dates",type=int,default=10)
    parser.add_argument("--output",default="bse-matches.json")
    args=parser.parse_args()
    result=asyncio.run(probe(json.loads(Path(args.catalog).read_text())["candidates"],max_dates=args.max_dates))
    Path(args.output).write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({"matched":len(result["matches"]),"failures":result["failures"]}))
    if not result["matches"]: raise SystemExit(1)
