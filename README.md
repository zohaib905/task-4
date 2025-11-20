# BookShelf API - Personal

Simple RESTful API to manage a personal book collection and track reading progress.

Features:
- Book CRUD (UUID ids)
- Reading progress logging
- Filtering, sorting, pagination
- Batch updates & deletes
- Analytics (background task cached in SQLite)

Run locally:

1. Create a virtualenv and install dependencies:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

2. Run with uvicorn:

```powershell
uvicorn app.main:app --reload
```

3. API available at `http://127.0.0.1:8000` and docs at `/docs`.

Tests:

```powershell
pytest -q
```

Docker:

```powershell
docker build -t bookshelf-api .
docker run -p 8000:8000 bookshelf-api
```
