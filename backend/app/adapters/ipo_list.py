"""Public facts-only CSV. Attribution required. Never treat reported gain as verified target."""
from .public_csv import PublicCSVAdapter

URL = "https://theipolist.in/data/ipos.csv"
CREDIT = "The IPO List (theipolist.in)"
COLUMNS = {"name","slug","url","symbol","board","status","open_date","close_date","allotment_date","listing_date","price_band_min_inr","price_band_max_inr","lot_size_shares","subscription_times","listing_gain_percent"}

def adapter():
    return PublicCSVAdapter(URL, {"theipolist.in"}, COLUMNS)

def normalize_candidate(row):
    board = (row.get("board") or "").lower()
    return {
        "ipo_id": "theipolist:" + row["slug"],
        "name": row.get("name"),
        "raw_board": row.get("board"),
        "board": board if board in {"mainboard","sme"} else None,
        "open_date": row.get("open_date"),
        "close_date": row.get("close_date"),
        "allotment_date": row.get("allotment_date"),
        "price_band_min_inr": row.get("price_band_min_inr"),
        "price_band_max_inr": row.get("price_band_max_inr"),
        "lot_size_shares": row.get("lot_size_shares"),
        "listing_date": row.get("listing_date"),
        "symbol": row.get("symbol"),
        "status": row.get("status"),
        "reported_subscription": row.get("subscription_times"),
        "reported_listing_gain": row.get("listing_gain_percent"),
        "issue_price": None,
        "listing_open_price": None,
        "feature_as_of": None,
        "provenance_verified": False,
        "source": URL,
        "attribution": CREDIT,
        "attribution_url": "https://theipolist.in/ipo-data",
    }
