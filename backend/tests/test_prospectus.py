from app.adapters.prospectus import extract_pages

def test_candidates():
    result=extract_pages(["Price band Rs. 90 to Rs. 100","Final issue price: INR 98. Profit after tax 20"],"a"*64)
    assert len(result["price_candidates"])==1
    assert result["price_candidates"][0]["value"]=="98"
    assert result["price_candidates"][0]["page"]==2
    assert not result["price_candidates"][0]["verified"]
    assert result["financial_review_locations"][0]["page"]==2
