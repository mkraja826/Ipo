"""Conservative eligibility checks; never infer feature availability from listing date."""
from datetime import datetime
from decimal import Decimal

def eligibility(row: dict) -> list[str]:
    reasons = []
    if row.get("mock"):
        reasons.append("mock_record")
    for field in ("ipo_id", "board", "listing_date", "feature_as_of", "issue_price", "listing_open_price"):
        if row.get(field) is None:
            reasons.append("missing_" + field)
    if row.get("board") not in ("mainboard", "sme"):
        reasons.append("invalid_board")
    if row.get("listing_date") and row.get("feature_as_of"):
        try:
            if datetime.fromisoformat(row["feature_as_of"]).date() >= datetime.fromisoformat(row["listing_date"]).date():
                reasons.append("lookahead")
        except ValueError:
            reasons.append("invalid_date")
    if not row.get("provenance_verified"):
        reasons.append("unverified_provenance")
    for field in ("issue_price", "listing_open_price"):
        if row.get(field) is not None:
            try:
                value = Decimal(str(row[field]))
                if not value.is_finite() or value <= 0:
                    reasons.append("invalid_" + field)
            except ArithmeticError:
                reasons.append("invalid_" + field)
    return reasons

def completeness(rows: list[dict], fields: list[str]) -> dict:
    return {field: {"present": sum(row.get(field) is not None for row in rows), "total": len(rows)} for field in fields}
