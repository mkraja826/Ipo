from datetime import date
import io,zipfile
from app.adapters.bse_archive import parse_bse_archive

def test_bse_opening_price():
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,"w") as z:
        z.writestr("sample.csv","TradDt,FinInstrmId,OpnPric,ClsPric\n2025-01-02,123456,105,120\n")
    row=parse_bse_archive(buffer.getvalue(),date(2025,1,2),"123456")
    assert row["listing_open_price"]=="105"
    assert row["provenance_verified"] is False
    assert parse_bse_archive(buffer.getvalue(),date(2025,1,2),"999999") is None
