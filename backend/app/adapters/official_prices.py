"""Normalize manually verified official exchange evidence; no live endpoint assumed."""
from decimal import Decimal
from datetime import date
from urllib.parse import urlparse

HOSTS = {"nseindia.com","www.nseindia.com","nsearchives.nseindia.com","bseindia.com","www.bseindia.com","api.bseindia.com"}

def enrich(candidate, evidence):
    if not candidate.get("symbol") or candidate["symbol"] != evidence.get("symbol"):
        raise ValueError("Symbol mismatch")
    if date.fromisoformat(candidate["listing_date"]) != date.fromisoformat(evidence["listing_date"]):
        raise ValueError("Listing date mismatch")
    for field in ("issue_price_source","opening_price_source"):
        url = urlparse(evidence[field])
        if url.scheme != "https" or url.hostname not in HOSTS or url.username or url.password:
            raise ValueError("Official exchange evidence required")
    if evidence.get("price_type") != "listing_open":
        raise ValueError("Opening price required")
    issue, opening = (Decimal(str(evidence[k])) for k in ("issue_price","listing_open_price"))
    if any(not p.is_finite() or p <= 0 for p in (issue, opening)):
        raise ValueError("Invalid price")
    return {**candidate, "issue_price": str(issue), "listing_open_price": str(opening),
            "actual_listing_gain_pct": str((opening/issue-1)*100),
            "price_evidence": dict(evidence), "provenance_verified": False}
