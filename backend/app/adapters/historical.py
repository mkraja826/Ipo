import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

NUMERIC = {"issue_price", "issue_size_inr", "fresh_issue_inr", "ofs_pct", "anchor_pct", "qib_x", "nii_x", "retail_x", "total_x", "ipo_pe", "peer_median_pe", "nifty_5d", "nifty_20d", "smallcap_5d", "smallcap_20d", "sector_10d_listing_gain", "last_15_listing_gain", "listing_open_price", "actual_listing_gain_pct"}

def load_history(path: Path) -> list[dict]:
    rows, seen = [], set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = NUMERIC | {"ipo_id", "board", "sector", "listing_date", "feature_as_of"}
        if not required <= set(reader.fieldnames or []):
            raise ValueError("Missing historical columns")
        for row in reader:
            clean = {key: (row[key] or "").strip() or None for key in required}
            if not clean["ipo_id"] or clean["ipo_id"] in seen:
                raise ValueError("Missing or duplicate IPO identifier")
            if clean["board"] not in {"mainboard", "sme"}:
                raise ValueError("Invalid board")
            for key in NUMERIC:
                if clean[key] is not None:
                    value = Decimal(clean[key])
                    if not value.is_finite():
                        raise ValueError("Non-finite number")
                    clean[key] = value
            for key in ("issue_price", "listing_open_price"):
                if clean[key] is not None and clean[key] <= 0:
                    raise ValueError("Price must be positive")
            if clean["feature_as_of"] and clean["listing_date"]:
                if datetime.fromisoformat(clean["feature_as_of"]).date() >= datetime.fromisoformat(clean["listing_date"]).date():
                    raise ValueError("Features must predate listing day")
            if clean["issue_price"] is not None and clean["listing_open_price"] is not None:
                actual = (clean["listing_open_price"] / clean["issue_price"] - 1) * 100
                if clean["actual_listing_gain_pct"] is not None and abs(actual - clean["actual_listing_gain_pct"]) > Decimal("0.01"):
                    raise ValueError("Listing gain inconsistent with opening price")
                clean["actual_listing_gain_pct"] = actual
            seen.add(clean["ipo_id"])
            rows.append(clean)
    return rows
