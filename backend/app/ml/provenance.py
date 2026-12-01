from datetime import datetime
from urllib.parse import urlparse

def timestamp(value):
    dt=datetime.fromisoformat(value)
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("Timezone required")
    return dt

def feature_evidence_errors(row, fields):
    errors=[]
    try:
        cutoff=timestamp(row["feature_as_of"])
    except (KeyError,TypeError,ValueError):
        return ["invalid_feature_cutoff"]
    evidence=row.get("feature_evidence") or {}
    for field in fields:
        if row.get(field) is None:
            continue
        item=evidence.get(field)
        if not isinstance(item,dict):
            errors.append(field+":missing_evidence")
            continue
        try:
            url=urlparse(item["source_url"])
            if url.scheme!="https" or not url.hostname or url.username or url.password:
                raise ValueError("Invalid source")
            if timestamp(item["published_at"])>cutoff:
                raise ValueError("Future publication")
            if item["value"]!=row[field] or item.get("verified") is not True:
                raise ValueError("Unverified value")
            if len(item["sha256"])!=64 or any(c not in "0123456789abcdef" for c in item["sha256"]):
                raise ValueError("Invalid evidence hash")
        except (KeyError,TypeError,ValueError):
            errors.append(field+":invalid_evidence")
    return errors
