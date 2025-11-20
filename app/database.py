from sqlmodel import create_engine, SQLModel, Session
from typing import Optional
import os

DATABASE_URL = "sqlite:///./books.db"


def get_engine(database_url: Optional[str] = None):
    # Allow overriding via parameter or environment variable for testing
    url = database_url or os.environ.get("DATABASE_URL") or DATABASE_URL
    # For SQLite, enable check_same_thread for single-thread use
    return create_engine(url, connect_args={"check_same_thread": False})

def create_db_and_tables(engine=None):
    eng = engine or get_engine()
    SQLModel.metadata.create_all(eng)

def get_session(engine=None):
    eng = engine or get_engine()
    return Session(eng)
