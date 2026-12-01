from app.ml.backtest import features,target,FEATURES
from app.ml.eligibility import eligibility
from app.ml.provenance import feature_evidence_errors
from app.ml.split import chronological_split

def benchmark_loss(rows, calibration_start, test_start):
    eligible=[r for r in rows if not eligibility(r) and not feature_evidence_errors(r, FEATURES[:-1]) ]
    if len(eligible)<150:
        return {"status":"insufficient_eligible_records","eligible":len(eligible)}
    if calibration_start>=test_start:
        raise ValueError("Invalid chronological boundaries")
    from sklearn.pipeline import make_pipeline
    from sklearn.impute import SimpleImputer
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import brier_score_loss,log_loss
    pre,test=chronological_split(eligible,test_start)
    train,cal=chronological_split(pre,calibration_start)
    labels=lambda rs:[int(target(r)<0) for r in rs]
    if len(set(labels(train)))<2 or len(set(labels(cal)))<2:
        return {"status":"insufficient_class_diversity"}
    model=make_pipeline(SimpleImputer(strategy="median",add_indicator=True),StandardScaler(),LogisticRegression(max_iter=1000))
    model.fit([features(r) for r in train],labels(train))
    calibrator=LogisticRegression()
    calibrator.fit(model.decision_function([features(r) for r in cal]).reshape(-1,1),labels(cal))
    p=calibrator.predict_proba(model.decision_function([features(r) for r in test]).reshape(-1,1))[:,1]
    y=labels(test)
    return {"status":"research_only","eligible":len(eligible),"test_count":len(test),"brier_score":float(brier_score_loss(y,p)),"log_loss":float(log_loss(y,p,labels=[0,1])),"observed_loss_rate":sum(y)/len(y),"mean_predicted_loss_probability":float(p.mean())}
