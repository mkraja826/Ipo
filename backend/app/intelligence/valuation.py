from statistics import median
from math import isfinite

def relative_pe(ipo_pe: float | None, peer_pes: list[float | None]) -> dict:
    valid = [p for p in peer_pes if p is not None and isfinite(p) and p > 0]
    benchmark = median(valid) if valid else None
    premium = (ipo_pe / benchmark - 1)*100 if benchmark is not None and ipo_pe is not None and isfinite(ipo_pe) and ipo_pe > 0 else None
    return {"peer_median_pe": benchmark, "pe_premium_pct": premium, "eligible_peer_count": len(valid)}
