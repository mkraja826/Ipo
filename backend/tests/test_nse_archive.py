from datetime import date
import io,zipfile
from app.adapters.nse_archive import parse_archive

def test_archive_open_not_close():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer,"w") as z:
        z.writestr("sample.csv","TradDt,TckrSymb,SctySrs,OpnPric,ClsPric\n2025-01-01,EXAMPLE,EQ,125,140\n")
    result = parse_archive(buffer.getvalue(),date(2025,1,1),"EXAMPLE")
    assert result["listing_open_price"] == "125"
    assert result["provenance_verified"] is False
    assert parse_archive(buffer.getvalue(),date(2025,1,1),"OTHER") is None
