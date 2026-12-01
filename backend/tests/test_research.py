from app.ml.research import correlation, research_report

def test_empty_report():
    report = research_report([])
    assert report["eligible"] == 0
    assert report["groups"]["all"]["factors"]["qib_x"]["pearson"] is None

def test_correlation():
    assert correlation([(1,2),(2,4),(3,6)]) == 1
    assert correlation([(1,2),(1,4)]) is None

def test_mock_excluded():
    assert research_report([{"mock": True}])["eligible"] == 0
