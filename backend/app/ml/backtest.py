"""Research benchmark only; never activates production predictions."""
from datetime import date
import math
from app.ml.eligibility import eligibility
from app.ml.provenance import feature_evidence_errors
from app.ml.split import chronological_split

FEATURES=("qib_x","nii_x","retail_x","total_x","issue_size_inr","ofs_pct","anchor_pct","ipo_pe","peer_median_pe","nifty_5d","nifty_20d","smallcap_5d","smallcap_20d","sector_10d_listing_gain","last_15_listing_gain","is_sme")

def target(row):
    return 100*(float(row["listing_open_price"])/float(row["issue_price"])-1)

def features(row):
    return [float(row["board"]=="sme") if k=="is_sme" else float(row[k]) if row.get(k) is not None else math.nan for k in FEATURES]

def benchmark(rows, calibration_start:date, test_start:date):
    eligible=[r for r in rows if not eligibility(r) and not feature_evidence_errors(r, FEATURES[:-1]) ]
    if len(eligible)<150:
        return {"status":"insufficient_eligible_records","eligible":len(eligible),"minimum":150}
    if calibration_start>=test_start:
        raise ValueError("Invalid chronological boundaries")
    from sklearn.inspection import permutation_importance
    from sklearn.pipeline import make_pipeline
    from sklearn.impute import SimpleImputer
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import Ridge
    from sklearn.ensemble import HistGradientBoostingRegressor
    pre,test=chronological_split(eligible,test_start)
    train,cal=chronological_split(pre,calibration_start)
    models={"ridge":make_pipeline(SimpleImputer(strategy="median",add_indicator=True),StandardScaler(),Ridge()),"hist_gradient":HistGradientBoostingRegressor(random_state=42)}
    results={}
    for name,model in models.items():
        model.fit([features(r) for r in train],[target(r) for r in train])
        residuals=sorted(abs(target(r)-p) for r,p in zip(cal,model.predict([features(r) for r in cal])))
        rank=math.ceil((len(cal)+1)*0.9)
        radius=residuals[rank-1] if rank<=len(cal) else None
        pairs=list(zip([target(r) for r in test],model.predict([features(r) for r in test])))
        results[name]={"mae":sum(abs(y-p) for y,p in pairs)/len(pairs),"direction_accuracy":sum((y>=0)==(p>=0) for y,p in pairs)/len(pairs),"interval_radius":radius,"interval_coverage":sum(abs(y-p)<=radius for y,p in pairs)/len(pairs) if radius is not None else None}
        importance=permutation_importance(model,[features(r) for r in test],[target(r) for r in test],scoring="neg_mean_absolute_error",n_repeats=10,random_state=42)
        results[name]["feature_importance"]={k:{"mae_increase":float(m),"std":float(s)} for k,m,s in zip(FEATURES,importance.importances_mean,importance.importances_std)}
    return {"status":"research_only","eligible":len(eligible),"train":len(train),"calibration":len(cal),"test":len(test),"models":results}
