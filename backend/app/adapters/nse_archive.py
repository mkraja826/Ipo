"""Candidate NSE cash-market archive integration; connectivity must be tested."""
from datetime import date
from decimal import Decimal
import csv
import io
import zipfile
import httpx

def archive_url(day: date):
    return f"https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_{day:%Y%m%d}_F_0000.csv.zip"

def parse_archive(raw: bytes, day: date, symbol: str):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        members = [m for m in z.infolist() if m.filename.lower().endswith(".csv")]
        if len(members) != 1 or members[0].file_size > 30_000_000:
            raise ValueError("Unexpected archive")
        with z.open(members[0]) as f:
            rows = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"))
            required = {"TradDt","TckrSymb","SctySrs","OpnPric"}
            if not required.issubset(rows.fieldnames or []):
                raise ValueError("Unexpected archive schema")
            matches = [r for r in rows if r["TradDt"] == day.isoformat() and r["TckrSymb"] == symbol]
    if len(matches) != 1:
        return None
    row = matches[0]
    price = Decimal(row["OpnPric"])
    if not price.is_finite() or price <= 0:
        return None
    return {"symbol":symbol,"listing_date":day.isoformat(),"listing_open_price":str(price),
            "series":row["SctySrs"],"opening_price_source":archive_url(day),"price_type":"listing_open",
            "provenance_verified":False}

async def fetch_archive(day: date):
    async with httpx.AsyncClient(timeout=20, follow_redirects=False) as client:
        async with client.stream("GET", archive_url(day)) as response:
            response.raise_for_status()
            data = bytearray()
            async for chunk in response.aiter_bytes():
                data.extend(chunk)
                if len(data)>10_000_000:
                    raise ValueError("Archive too large")
            return bytes(data)
