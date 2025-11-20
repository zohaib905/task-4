from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from sqlmodel import Session
from uuid import UUID
from .. import schemas, models
from ..database import get_engine, get_session
from ..crud import create_book, get_book, update_book, delete_book, list_books, batch_update_status, batch_delete

router = APIRouter(prefix="/books", tags=["books"])


def get_db():
    with get_session(get_engine()) as session:
        yield session


@router.post("/", response_model=schemas.BookRead)
def create_book_endpoint(payload: schemas.BookCreate, session: Session = Depends(get_db)):
    book = models.Book(**payload.dict())
    return create_book(session, book)


@router.get("/{book_id}", response_model=schemas.BookRead)
def get_book_endpoint(book_id: UUID, session: Session = Depends(get_db)):
    b = get_book(session, book_id)
    if not b:
        raise HTTPException(status_code=404, detail="Book not found")
    return b


@router.put("/{book_id}", response_model=schemas.BookRead)
def update_book_endpoint(book_id: UUID, payload: schemas.BookUpdate, session: Session = Depends(get_db)):
    b = get_book(session, book_id)
    if not b:
        raise HTTPException(status_code=404, detail="Book not found")
    data = payload.dict(exclude_unset=True)
    return update_book(session, b, data)


@router.delete("/{book_id}")
def delete_book_endpoint(book_id: UUID, session: Session = Depends(get_db)):
    b = get_book(session, book_id)
    if not b:
        raise HTTPException(status_code=404, detail="Book not found")
    delete_book(session, b)
    return {"deleted": True}


@router.get("/", response_model=schemas.PaginatedBooks)
def list_books_endpoint(
    author: Optional[str] = Query(None),
    genre: Optional[str] = Query(None),
    status: Optional[models.BookStatus] = Query(None),
    sort: Optional[str] = Query(None, description="added_at,title,pages"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    session: Session = Depends(get_db),
):
    filters = {"author": author, "genre": genre, "status": status}
    books, total = list_books(session, filters, sort, page, page_size)
    return {"items": books, "total": total, "page": page, "page_size": page_size}


@router.post("/batch/status")
def batch_status(payload: schemas.BatchStatusUpdate, session: Session = Depends(get_db)):
    count = batch_update_status(session, payload.filter_author, payload.filter_genre, payload.filter_status, payload.new_status)
    return {"updated": count}


@router.delete("/")
def batch_delete_endpoint(filter_author: Optional[str] = Query(None), filter_genre: Optional[str] = Query(None), filter_status: Optional[models.BookStatus] = Query(None), session: Session = Depends(get_db)):
    count = batch_delete(session, filter_author, filter_genre, filter_status)
    return {"deleted": count}
