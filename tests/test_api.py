import os
import pytest
from sqlmodel import SQLModel
from app.database import get_engine


@pytest.fixture(autouse=True)
def setup_db_and_app(tmp_path, monkeypatch):
    # use a temporary SQLite file for isolation and point the app to it
    db_file = tmp_path / "test.db"
    database_url = f"sqlite:///{db_file}"
    # ensure app uses this DB URL
    monkeypatch.setenv("DATABASE_URL", database_url)
    engine = get_engine(database_url)
    SQLModel.metadata.create_all(engine)
    yield


def test_crud_flow():
    # import app after env is set so startup uses the test DB
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)

    # create book
    payload = {"title": "Dune", "author": "Frank Herbert", "genre": "SCI-FI", "pages": 412}
    r = client.post("/books/", json=payload)
    assert r.status_code == 200
    book = r.json()
    book_id = book["id"]

    # get book
    r = client.get(f"/books/{book_id}")
    assert r.status_code == 200

    # update book
    r = client.put(f"/books/{book_id}", json={"status": "READING"})
    assert r.status_code == 200

    # list books
    r = client.get("/books/?genre=SCI-FI")
    assert r.status_code == 200

    # add reading progress
    rp = {"book_id": book_id, "pages_read": 50}
    r = client.post("/reading-progress/", json=rp)
    assert r.status_code == 200

    # analytics
    r = client.get("/analytics/")
    assert r.status_code == 200
