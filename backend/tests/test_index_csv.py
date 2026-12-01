import pytest
from app.adapters.index_csv import parse_index_csv

def test_index_csv():
    raw=b'Date,Close\n02-Jan-2025,"23,500.25"\n01-Jan-2025,23400\n'
    result=parse_index_csv(raw,index_name="Nifty 50")
    assert str(result["closes"][1][1])=="23500.25"
    assert not result["verified"]
    with pytest.raises(ValueError):
        parse_index_csv(raw+b"01-Jan-2025,23500\n",index_name="Nifty 50")
