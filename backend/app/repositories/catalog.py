import json
from sqlalchemy import text
from app.database import initialize_database

def replace_catalog(url, dataset):
    sessions=initialize_database(url)
    with sessions.begin() as session:
        session.execute(text("CREATE TABLE IF NOT EXISTS ipo_catalog (id INTEGER PRIMARY KEY CHECK (id=1), payload TEXT NOT NULL)"))
        session.execute(text("INSERT INTO ipo_catalog (id,payload) VALUES (1,:payload) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload"),{"payload":json.dumps(dataset,allow_nan=False)})

def read_catalog(url):
    sessions=initialize_database(url)
    with sessions.begin() as session:
        session.execute(text("CREATE TABLE IF NOT EXISTS ipo_catalog (id INTEGER PRIMARY KEY CHECK (id=1), payload TEXT NOT NULL)"))
        value=session.execute(text("SELECT payload FROM ipo_catalog WHERE id=1")).scalar_one_or_none()
        return json.loads(value) if value is not None else None
