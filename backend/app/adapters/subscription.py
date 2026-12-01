from datetime import datetime
from decimal import Decimal

CATEGORIES={"qib","nii","retail","individual","total"}

def normalize_subscription(row):
    observed=datetime.fromisoformat(row["observed_at"])
    fetched=datetime.fromisoformat(row["fetched_at"])
    if observed.utcoffset() is None or fetched.utcoffset() is None or observed>fetched:
        raise ValueError("Invalid observation timestamps")
    if row["board"] not in ("mainboard","sme"):
        raise ValueError("Unsupported board")
    result={}
    for category in CATEGORIES:
        item=row.get("categories",{}).get(category)
        if item is None:
            result[category+"_x"]=None
            continue
        offered=Decimal(str(item["offered"]))
        bid=Decimal(str(item["bid"]))
        if not offered.is_finite() or not bid.is_finite() or offered<=0 or bid<0 or offered%1 or bid%1:
            raise ValueError("Invalid share quantities")
        result[category+"_x"]=str(bid/offered)
    return {"ipo_id":row["ipo_id"],"board":row["board"],"observed_at":observed.isoformat(),"fetched_at":fetched.isoformat(),"source":row["source"],"mock":bool(row.get("mock",False)),"verified":False,**result}
