from app.repositories.catalog import read_catalog,replace_catalog

def test_catalog_replace(tmp_path):
    url="sqlite:///"+str(tmp_path/"catalog.db")
    assert read_catalog(url) is None
    replace_catalog(url,{"candidates":[{"ipo_id":"a"}]})
    assert read_catalog(url)["candidates"][0]["ipo_id"]=="a"
    replace_catalog(url,{"candidates":[{"ipo_id":"b"}]})
    assert read_catalog(url)["candidates"]==[{"ipo_id":"b"}]
