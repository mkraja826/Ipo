from datetime import date
import pytest
from app.ml.walk_forward import walk_forward

def test_empty_history():
    result=walk_forward([],[(date(2025,1,1),date(2025,2,1),date(2025,3,1))])
    assert result["windows"][0]["gain"]["status"]=="insufficient_eligible_records"

def test_overlap():
    window=(date(2025,1,1),date(2025,2,1),date(2025,3,1))
    with pytest.raises(ValueError,match="Overlapping"):
        walk_forward([], [window,window])
