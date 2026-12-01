from fastapi import FastAPI, HTTPException, Query
from pathlib import Path
import json, os

app = FastAPI(title="IPO Intelligence", version="0.1.0")

def candidates():
    if os.environ.get('IPO_DATABASE_URL'):
        from app.repositories.catalog import read_catalog
        return read_catalog(os.environ['IPO_DATABASE_URL'])
    path = Path(os.environ.get("IPO_CANDIDATES_PATH", "artifacts/candidates.json"))
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))

def public_row(row):
    return {k:row.get(k) for k in ("ipo_id","name","board","listing_date","open_date","close_date","allotment_date","price_band_min_inr","price_band_max_inr","lot_size_shares","symbol","status","attribution","attribution_url")} | {
        "estimated_listing_gain": None,
        "prediction_label": "Estimated Listing Gain (model)",
        "health_score": None,
        "prediction_status": "insufficient_verified_data",
        "health_status": "scoring_policy_pending",
    }

@app.get("/health")
def health():
    return {"status":"ok","dataset_available":candidates() is not None}

@app.get("/api/ipos")
def list_ipos(board: str | None = None, offset: int = Query(0,ge=0), limit: int = Query(50,ge=1,le=200)):
    if board not in (None,"mainboard","sme"):
        raise HTTPException(400,"Unsupported board")
    data = candidates()
    if data is None:
        return {"items":[],"total":0,"data_status":"unavailable"}
    rows = [r for r in data["candidates"] if r.get("board") in ("mainboard","sme") and (board is None or r["board"]==board)]
    return {"items":[public_row(r) for r in rows[offset:offset+limit]],"total":len(rows),"data_status":"candidate_only","fetched_at":data.get("fetched_at"),"stale":data.get("stale")}

@app.get("/api/ipos/{ipo_id}")
def detail(ipo_id: str):
    data = candidates()
    if data:
        for row in data["candidates"]:
            if row["ipo_id"]==ipo_id and row.get("board") in ("mainboard","sme"):
                return public_row(row)
    raise HTTPException(404,"IPO not found")
