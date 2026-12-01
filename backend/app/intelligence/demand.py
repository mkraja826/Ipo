from datetime import datetime
from math import isfinite

CATEGORIES = ("qib", "nii", "retail", "individual", "total")

def demand_features(snapshots: list[dict], as_of: datetime) -> dict:
    if as_of.utcoffset() is None:
        raise ValueError("Timezone required")
    eligible = sorted((r for r in snapshots if r["observed_at"] <= as_of and r["fetched_at"] <= as_of), key=lambda r: r["observed_at"])
    result = {}
    for category in CATEGORIES:
        points = [(r["observed_at"], r.get(category)) for r in eligible if r.get(category) is not None]
        if any(not isfinite(v) or v < 0 for _, v in points):
            raise ValueError("Invalid subscription multiple")
        result[category + "_x"] = points[-1][1] if points else None
        result[category + "_change"] = points[-1][1] - points[-2][1] if len(points) >= 2 else None
    return result
