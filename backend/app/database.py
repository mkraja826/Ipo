from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models.storage import Base

def initialize_database(url: str):
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)
