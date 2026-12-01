from datetime import datetime
from app.database import initialize_database
from app.repositories.subscriptions import store_subscription,subscription_history

def test_history():
    sessions=initialize_database("sqlite:///:memory:")
    row={"ipo_id":"a","board":"sme","observed_at":"2025-01-01T10:00:00+05:30","fetched_at":"2025-01-01T10:01:00+05:30","source":"synthetic","mock":True,"categories":{"qib":{"offered":100,"bid":250}}}
    with sessions() as session:
        store_subscription(session,row)
        store_subscription(session,row)
        session.commit()
        cutoff=datetime.fromisoformat("2025-01-01T10:02:00+05:30")
        assert subscription_history(session,"a",cutoff)==[]
        assert len(subscription_history(session,"a",cutoff,include_mock=True))==1
        assert subscription_history(session,"a",datetime.fromisoformat("2025-01-01T10:00:00+05:30"),include_mock=True)==[]
