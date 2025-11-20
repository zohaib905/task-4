from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from enum import Enum
from uuid import UUID, uuid4
from datetime import datetime


class BookStatus(str, Enum):
    NOT_STARTED = "NOT_STARTED"
    READING = "READING"
    COMPLETED = "COMPLETED"


class Book(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    title: str = Field(..., min_length=2)
    author: str = Field(...)
    genre: Optional[str] = None
    pages: Optional[int] = None
    status: BookStatus = Field(default=BookStatus.NOT_STARTED)
    added_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ReadingProgress(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    book_id: UUID = Field(foreign_key="book.id")
    pages_read: int
    date: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = None


class AnalyticsCache(SQLModel, table=True):
    id: Optional[int] = Field(default=1, primary_key=True)
    computed_at: Optional[datetime] = None
    total_pages_this_month: Optional[int] = 0
    count_not_started: Optional[int] = 0
    count_reading: Optional[int] = 0
    count_completed: Optional[int] = 0
    avg_pages_reading_completed: Optional[float] = 0.0
