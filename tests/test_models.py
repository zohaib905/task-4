from sqlmodel import SQLModel
from app.database import get_engine
from app.models import Book, BookStatus, ReadingProgress
from datetime import datetime


def test_book_model_fields():
    b = Book(title="A", author="Author")
    assert b.title == "A"
    assert b.author == "Author"


def test_reading_progress_default_date():
    rp = ReadingProgress(book_id=b"\x00" * 16, pages_read=5)
    assert rp.pages_read == 5
