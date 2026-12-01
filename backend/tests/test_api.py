import json
from fastapi.testclient import TestClient
from app.api import app

def test_candidate_only(tmp_path,monkeypatch):
    path=tmp_path/"candidates.json"
    path.write_text(json.dumps({"candidates":[{"ipo_id":"one","board":"sme","reported_listing_gain":50},{"ipo_id":"two","board":None}]}))
    monkeypatch.setenv("IPO_CANDIDATES_PATH",str(path))
    client=TestClient(app)
    data=client.get("/api/ipos").json()
    assert data["total"]==1
    assert data["items"][0]["estimated_listing_gain"] is None
    assert data["items"][0]["health_score"] is None
    assert "reported_listing_gain" not in data["items"][0]
    assert client.get("/api/ipos/two").status_code==404
    assert client.get("/api/ipos?limit=201").status_code==422
