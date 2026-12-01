from datetime import date
from decimal import Decimal

ALLOWED_INDICES={"^NSEI","^NSEBANK","^CNXSC","^CNXSMALLCAP","^NSESMALLCAP"}

def historical_closes(symbol,start,end):
    """Optional research adapter; end is exclusive. Not official listing evidence."""
    if symbol not in ALLOWED_INDICES:
        raise ValueError("Unsupported research symbol")
    if not isinstance(start,date) or not isinstance(end,date) or start>=end or (end-start).days>366:
        raise ValueError("Invalid history window")
    import yfinance as yf
    frame=yf.Ticker(symbol).history(start=start.isoformat(),end=end.isoformat(),auto_adjust=False,timeout=15,raise_errors=True)
    result=[]
    for stamp,row in frame.iterrows():
        day=stamp.date()
        value=Decimal(str(row["Close"]))
        if start<=day<end and value.is_finite() and value>0:
            result.append((day,value))
    if not result:
        raise OSError("No usable market history")
    return {"source":"Yahoo Finance (unofficial)","verified":False,"research_only":True,"closes":result}
