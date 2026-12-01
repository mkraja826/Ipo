import json
from datetime import date,timedelta
from app.adapters.yahoo_history import historical_closes
from app.adapters.market import market_returns

def main():
    end=date.today()
    report={}
    for symbol in ("^NSEI","^CNXSC"):
        try:
            data=historical_closes(symbol,end-timedelta(days=90),end)
            report[symbol]={"status":"available","count":len(data["closes"]),"returns":market_returns(data["closes"],end),"verified":False}
        except Exception as exc:
            report[symbol]={"status":"unavailable","error_type":type(exc).__name__}
    print(json.dumps(report,default=str))
    if any(r["status"]!="available" for r in report.values()):
        raise SystemExit(1)

if __name__=="__main__":
    main()
