import pytest
from app.intelligence.health import health_score,WEIGHTS

def test_policy_pending():
    assert health_score(dict.fromkeys(WEIGHTS,90))["score"] is None

@pytest.mark.parametrize("value,grade",[(80,"A"),(65,"B"),(50,"C"),(49,"D")])
def test_grade(value,grade):
    assert health_score(dict.fromkeys(WEIGHTS,value),minimum_completeness=1,formulas_approved=True)["grade"]==grade

def test_missing_withheld():
    assert health_score({"subscription":90},minimum_completeness=0.2,formulas_approved=True)["score"] is None
