import sys
import pathlib
root = pathlib.Path(__file__).resolve().parents[1]
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from fastapi.testclient import TestClient
from app.main import app
import json

client = TestClient(app)

def pretty(o):
    print(json.dumps(o, indent=2, default=str))

def run():
    print("1) Create book")
    payload = {"title": "Repro Book", "author": "Tester", "genre": "TEST", "pages": 123}
    r = client.post("/books/", json=payload)
    print("POST /books/ ->", r.status_code)
    book = r.json()
    pretty(book)
    book_id = book["id"]

    print("\n2) Update book status to READING")
    r = client.put(f"/books/{book_id}", json={"status": "READING", "title": "Repro Book Updated"})
    print("PUT /books/{id} ->", r.status_code)
    updated = r.json()
    pretty(updated)

    print("\n3) Get by id")
    r = client.get(f"/books/{book_id}")
    print("GET /books/{id} ->", r.status_code)
    pretty(r.json())

    print("\n4) List all books")
    r = client.get("/books/")
    print("GET /books/ ->", r.status_code)
    pretty(r.json())

if __name__ == '__main__':
    run()
