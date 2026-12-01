import argparse,json
from pathlib import Path
from app.repositories.catalog import replace_catalog

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("dataset",type=Path)
    p.add_argument("--database",default="sqlite:///ipo.db")
    a=p.parse_args()
    dataset=json.loads(a.dataset.read_text())
    rows=dataset["candidates"]
    if not isinstance(rows,list) or not rows or len({r["ipo_id"] for r in rows})!=len(rows):
        raise ValueError("Invalid candidate catalog")
    replace_catalog(a.database,dataset)
    print("Imported",len(rows),"candidates")
