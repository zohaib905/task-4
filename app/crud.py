from typing import List, Optional, Tuple
from sqlmodel import select, Session
from uuid import UUID
from datetime import datetime
from .models import Book, ReadingProgress, BookStatus, AnalyticsCache


def create_book(session: Session, book: Book) -> Book:
    session.add(book)
    session.commit()
    session.refresh(book)
    return book


def get_book(session: Session, book_id: UUID) -> Optional[Book]:
    return session.get(Book, book_id)


def update_book(session: Session, book_obj: Book, data: dict) -> Book:
    for k, v in data.items():
        setattr(book_obj, k, v)
    book_obj.updated_at = datetime.utcnow()
    session.add(book_obj)
    session.commit()
    session.refresh(book_obj)
    return book_obj


def delete_book(session: Session, book_obj: Book) -> None:
    session.delete(book_obj)
    session.commit()


def list_books(session: Session, filters: dict, sort: Optional[str], page: int, page_size: int) -> Tuple[List[Book], int]:
    q = select(Book)
    if filters.get("author"):
        q = q.where(Book.author == filters["author"])
    if filters.get("genre"):
        q = q.where(Book.genre == filters["genre"])
    if filters.get("status"):
        q = q.where(Book.status == filters["status"])

    total = session.exec(q).all()
    total_count = len(total)

    if sort:
        if sort == "added_at":
            q = q.order_by(Book.added_at)
        elif sort == "title":
            q = q.order_by(Book.title)
        elif sort == "pages":
            q = q.order_by(Book.pages)

    offset = (page - 1) * page_size
    q = q.offset(offset).limit(page_size)
    results = session.exec(q).all()
    return results, total_count


def add_reading_progress(session: Session, rp: ReadingProgress) -> ReadingProgress:
    session.add(rp)
    session.commit()
    session.refresh(rp)
    return rp


def get_reading_history(session: Session, book_id: UUID) -> List[ReadingProgress]:
    q = select(ReadingProgress).where(ReadingProgress.book_id == book_id).order_by(ReadingProgress.date)
    return session.exec(q).all()


def batch_update_status(session: Session, filter_author: Optional[str], filter_genre: Optional[str], filter_status: Optional[BookStatus], new_status: BookStatus) -> int:
    q = select(Book)
    if filter_author:
        q = q.where(Book.author == filter_author)
    if filter_genre:
        q = q.where(Book.genre == filter_genre)
    if filter_status:
        q = q.where(Book.status == filter_status)

    items = session.exec(q).all()
    count = 0
    for b in items:
        b.status = new_status
        b.updated_at = datetime.utcnow()
        session.add(b)
        count += 1
    session.commit()
    return count


def batch_delete(session: Session, author: Optional[str], genre: Optional[str], status: Optional[BookStatus]) -> int:
    q = select(Book)
    if author:
        q = q.where(Book.author == author)
    if genre:
        q = q.where(Book.genre == genre)
    if status:
        q = q.where(Book.status == status)
    items = session.exec(q).all()
    count = 0
    for b in items:
        session.delete(b)
        count += 1
    session.commit()
    return count


def compute_analytics(session: Session) -> AnalyticsCache:
    from sqlmodel import func
    from datetime import datetime, timedelta

    now = datetime.utcnow()
    start_month = datetime(now.year, now.month, 1)

    # total pages read this month
    q = session.exec(
        select(func.sum(ReadingProgress.pages_read)).where(ReadingProgress.date >= start_month)
    )
    total_pages = q.one_or_none() or 0

    # counts per status
    q_not = session.exec(select(func.count()).where(Book.status == BookStatus.NOT_STARTED))
    q_reading = session.exec(select(func.count()).where(Book.status == BookStatus.READING))
    q_completed = session.exec(select(func.count()).where(Book.status == BookStatus.COMPLETED))

    count_not = q_not.one()
    count_reading = q_reading.one()
    count_completed = q_completed.one()

    # average pages for reading/completed
    q_avg = session.exec(select(func.avg(Book.pages)).where(Book.status.in_([BookStatus.READING, BookStatus.COMPLETED]), Book.pages != None))
    avg_pages = q_avg.one() or 0.0

    cache = session.get(AnalyticsCache, 1)
    if not cache:
        cache = AnalyticsCache(id=1)
    cache.computed_at = now
    cache.total_pages_this_month = int(total_pages or 0)
    cache.count_not_started = int(count_not or 0)
    cache.count_reading = int(count_reading or 0)
    cache.count_completed = int(count_completed or 0)
    cache.avg_pages_reading_completed = float(avg_pages or 0.0)
    session.add(cache)
    session.commit()
    session.refresh(cache)
    return cache
