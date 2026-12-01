from datetime import date,timedelta
from app.jobs.import_index_history import build_features

def test_point_in_time():
    start=date(2025,1,1)
    raw=("Date,Close\n"+"".join(f"{(start+timedelta(days=i)):%d-%b-%Y},{100+i}\n" for i in range(30))).encode()
    cutoff=start+timedelta(days=25)
    result=build_features(raw,"Nifty 50",[cutoff])
    assert result["features"][0]["return_5d"]== ( __import__("decimal").Decimal(124)/__import__("decimal").Decimal(119)-1)*100
    assert not result["verified"]
