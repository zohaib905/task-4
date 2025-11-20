from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import create_db_and_tables, get_engine
from .routes import books, reading, analytics

app = FastAPI(title="BookShelf API - Personal")

# Enable CORS for all origins (development only)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(books.router)
app.include_router(reading.router)
app.include_router(analytics.router)

@app.on_event("startup")
def on_startup():
    # create DB and tables
    create_db_and_tables(get_engine())
