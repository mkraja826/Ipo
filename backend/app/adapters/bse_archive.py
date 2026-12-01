"""Offline BSE UDiFF cash archive reader; no network endpoint assumed."""
import csv,io,zipfile
from decimal import Decimal

def parse_bse_archive(raw: bytes, day, security_code: str):
    if len(raw)>10_000_000:
        raise ValueError("Archive too large")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        members=[m for m in z.infolist() if m.filename.lower().endswith(".csv")]
        if len(members)!=1 or members[0].file_size>30_000_000:
            raise ValueError("Unexpected archive")
        with z.open(members[0]) as f:
            rows=csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig"))
            required={"TradDt","FinInstrmId","OpnPric"}
            if not required.issubset(rows.fieldnames or []):
                raise ValueError("Unexpected BSE schema")
            matches=[r for r in rows if r["TradDt"]==day.isoformat() and r["FinInstrmId"]==security_code]
    if len(matches)!=1:
        return None
    price=Decimal(matches[0]["OpnPric"])
    if not price.is_finite() or price<=0:
        return None
    return {"exchange":"BSE","security_code":security_code,"listing_date":day.isoformat(),
            "listing_open_price":str(price),"price_type":"listing_open","provenance_verified":False}
