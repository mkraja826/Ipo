from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlparse

HOSTS={"nseindia.com","www.nseindia.com","nsearchives.nseindia.com","bseindia.com","www.bseindia.com","www.sebi.gov.in","sebi.gov.in"}

def reconcile(candidate, issue, opening, evidence_dir:Path):
    values={}
    for kind,item in (("issue_price",issue),("listing_open_price",opening)):
        if item["ipo_id"]!=candidate["ipo_id"] or item["symbol"]!=candidate["symbol"] or item["price_type"]!=kind:
            raise ValueError("Evidence identity mismatch")
        if kind=="listing_open_price" and item["date"]!=candidate["listing_date"]:
            raise ValueError("Listing date mismatch")
        if kind=="issue_price" and item["date"]>candidate["listing_date"]:
            raise ValueError("Issue evidence after listing")
        url=urlparse(item["source_url"])
        if url.scheme!="https" or url.hostname not in HOSTS or url.username or url.password:
            raise ValueError("Unsupported evidence source")
        digest=item["sha256"]
        if len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("Invalid digest")
        path=evidence_dir/digest
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError("Evidence hash mismatch")
        value=Decimal(str(item["value"]))
        if not value.is_finite() or value<=0:
            raise ValueError("Invalid price")
        values[kind]=value
    gain=(values["listing_open_price"]/values["issue_price"]-1)*100
    return candidate | {k:str(v) for k,v in values.items()} | {"actual_listing_gain_pct":str(gain),"price_evidence":[issue,opening],"provenance_verified":False,"evidence_status":"local_integrity_checked_pending_source_review"}
