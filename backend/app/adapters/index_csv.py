import csv
from datetime import datetime
from decimal import Decimal
from io import StringIO
from hashlib import sha256

def parse_index_csv(raw,*,index_name,date_column="Date",close_column="Close",date_format="%d-%b-%Y"):
    if not raw or len(raw)>10*1024*1024:
        raise ValueError("Invalid CSV size")
    reader=csv.DictReader(StringIO(raw.decode("utf-8-sig")))
    if not {date_column,close_column}.issubset(reader.fieldnames or []):
        raise ValueError("Missing index history columns")
    closes={}
    for row in reader:
        day=datetime.strptime(row[date_column].strip(),date_format).date()
        value=Decimal(row[close_column].strip().replace(",",""))
        if day in closes or not value.is_finite() or value<=0:
            raise ValueError("Duplicate date or invalid close")
        closes[day]=value
    if not closes:
        raise ValueError("Empty index history")
    return {"index_name":index_name,"closes":sorted(closes.items()),"sha256":sha256(raw).hexdigest(),"verified":False}
