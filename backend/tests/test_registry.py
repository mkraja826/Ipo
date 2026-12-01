import pytest
from app.ml.registry import register_report,read_report

def test_registry(tmp_path):
    args={"code_revision":"abc","model_version":"research-v1"}
    rows=[{"ipo_id":"b"},{"ipo_id":"a"}]
    report={"status":"research_only"}
    key=register_report(tmp_path,rows,report,**args)
    assert register_report(tmp_path,list(reversed(rows)),report,**args)==key
    assert read_report(tmp_path,key)["activation"]=="disabled"
    (tmp_path/(key+".json")).write_text("{}")
    with pytest.raises(ValueError,match="integrity"):
        read_report(tmp_path,key)
