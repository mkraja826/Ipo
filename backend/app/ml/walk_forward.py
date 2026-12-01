from datetime import date
from app.ml.backtest import benchmark
from app.ml.loss_probability import benchmark_loss

def walk_forward(rows, windows):
    """Each window is (calibration_start, test_start, test_end), end exclusive."""
    previous_end=None
    reports=[]
    for calibration_start,test_start,test_end in windows:
        if not calibration_start<test_start<test_end:
            raise ValueError("Invalid window")
        if previous_end is not None and test_start<previous_end:
            raise ValueError("Overlapping test windows")
        previous_end=test_end
        subset=[r for r in rows if r.get("listing_date") and date.fromisoformat(r["listing_date"])<test_end]
        reports.append({"calibration_start":calibration_start.isoformat(),"test_start":test_start.isoformat(),"test_end":test_end.isoformat(),"gain":benchmark(subset,calibration_start,test_start),"loss":benchmark_loss(subset,calibration_start,test_start)})
    return {"status":"research_only","windows":reports}
