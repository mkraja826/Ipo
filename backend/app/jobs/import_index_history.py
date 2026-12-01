import argparse
import json
from pathlib import Path
from datetime import date
from app.adapters.index_csv import parse_index_csv
from app.adapters.market import market_returns

def build_features(raw,index_name,cutoffs):
    data=parse_index_csv(raw,index_name=index_name)
    return {"index_name":index_name,"sha256":data["sha256"],"verified":False,"features":[{"feature_as_of":day.isoformat(),**market_returns(data["closes"],day)} for day in sorted(set(cutoffs))]}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("csv")
    parser.add_argument("index_name")
    parser.add_argument("output")
    parser.add_argument("cutoffs",nargs="+")
    args=parser.parse_args()
    path=Path(args.csv)
    if path.stat().st_size>10*1024*1024:
        raise ValueError("File too large")
    report=build_features(path.read_bytes(),args.index_name,[date.fromisoformat(d) for d in args.cutoffs])
    Path(args.output).write_text(json.dumps(report,default=str,indent=2),encoding="utf-8")

if __name__=="__main__":
    main()
