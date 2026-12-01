"""Aggregate approved component scores only; no raw-feature scoring assumptions."""
import math

WEIGHTS={"subscription":20,"estimated_gain":10,"valuation":20,"financial_quality":20,"issue_structure":15,"backing_quality":10,"liquidity":5}

def health_score(components, *, minimum_completeness=None, formulas_approved=False):
    present={}
    for key in WEIGHTS:
        value=components.get(key)
        if value is None:
            continue
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or not 0<=value<=100:
            raise ValueError("Invalid component: "+key)
        present[key]=value
    coverage=sum(WEIGHTS[k] for k in present)/100
    result={"score":None,"grade":None,"weighted_completeness":coverage,"missing":[k for k in WEIGHTS if k not in present]}
    if not formulas_approved or minimum_completeness is None:
        return result | {"status":"scoring_policy_pending"}
    if not 0<minimum_completeness<=1:
        raise ValueError("Invalid completeness threshold")
    if coverage<minimum_completeness or coverage<1:
        return result | {"status":"insufficient_data"}
    score=sum(WEIGHTS[k]*present[k] for k in WEIGHTS)/100
    grade="A" if score>=80 else "B" if score>=65 else "C" if score>=50 else "D"
    return result | {"status":"computed","score":score,"grade":grade}
