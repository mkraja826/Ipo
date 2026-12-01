from decimal import Decimal
from datetime import date

UNITS={"inr":1,"thousand":1000,"lakh":100000,"million":1000000,"crore":10000000}
FIELDS={"revenue","pat","ebitda","debt","equity","operating_cash_flow"}

def normalize_financial_records(records):
    result=[]
    seen=set()
    for r in records:
        field=r["field"]
        if field not in FIELDS or r["unit"] not in UNITS:
            raise ValueError("Unsupported financial field or unit")
        start=date.fromisoformat(r["period_start"])
        end=date.fromisoformat(r["period_end"])
        published=date.fromisoformat(r["published_date"])
        if not start<end<=published:
            raise ValueError("Invalid reporting dates")
        if r["basis"] not in ("consolidated","standalone"):
            raise ValueError("Invalid reporting basis")
        key=(r["ipo_id"],field,start,end,r["basis"])
        if key in seen:
            raise ValueError("Duplicate financial observation")
        seen.add(key)
        value=Decimal(str(r["value"]))
        if not value.is_finite():
            raise ValueError("Invalid financial value")
        digest=r["sha256"]
        if len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest) or not isinstance(r["page"],int) or r["page"]<1:
            raise ValueError("Missing source reference")
        result.append(r|{"value_inr":str(value*UNITS[r["unit"]]),"verified":False,"review_status":"pending_source_verification"})
    return result
