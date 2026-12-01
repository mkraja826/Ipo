"""Descriptive research only; does not activate scoring coefficients."""
from math import isfinite
from statistics import mean
from .eligibility import eligibility

FEATURES = ("qib_x","nii_x","retail_x","total_x","issue_size_inr","ofs_pct","anchor_pct","ipo_pe","peer_median_pe","nifty_5d","nifty_20d","smallcap_5d","smallcap_20d","sector_10d_listing_gain","last_15_listing_gain")

def correlation(pairs):
    if len(pairs) < 2:
        return None
    xs, ys = zip(*pairs)
    mx, my = mean(xs), mean(ys)
    xx = sum((x-mx)**2 for x in xs)
    yy = sum((y-my)**2 for y in ys)
    return sum((x-mx)*(y-my) for x,y in pairs)/(xx*yy)**0.5 if xx and yy else None

def research_report(rows):
    eligible = [r for r in rows if not eligibility(r)]
    report = {"total": len(rows), "eligible": len(eligible), "groups": {}}
    for board in ("all","mainboard","sme"):
        group = [r for r in eligible if board == "all" or r["board"] == board]
        factors = {}
        for feature in FEATURES:
            pairs = []
            for row in group:
                if row.get(feature) is None:
                    continue
                x = float(row[feature])
                y = (float(row["listing_open_price"])/float(row["issue_price"])-1)*100
                if isfinite(x) and isfinite(y):
                    pairs.append((x,y))
            factors[feature] = {"sample_size": len(pairs), "pearson": correlation(pairs)}
        report["groups"][board] = {"count": len(group), "factors": factors}
    return report
