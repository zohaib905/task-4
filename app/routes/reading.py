from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from uuid import UUID
from .. import schemas, models
from ..database import get_engine, get_session
from ..crud import add_reading_progress, get_reading_history, get_book

router = APIRouter(prefix="/reading-progress", tags=["reading"])


def get_db():
    with get_session(get_engine()) as session:
        yield session


@router.post("/", response_model=schemas.ReadingProgressRead)
def log_progress(payload: schemas.ReadingProgressCreate, session: Session = Depends(get_db)):
    book = get_book(session, payload.book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    if book.pages is not None and payload.pages_read > book.pages:
        raise HTTPException(status_code=400, detail="pages_read cannot exceed total book pages")

    rp = models.ReadingProgress(**payload.dict(exclude_none=True))
    return add_reading_progress(session, rp)


@router.get("/{book_id}")
def get_history(book_id: UUID, session: Session = Depends(get_db)):
    return get_reading_history(session, book_id)
