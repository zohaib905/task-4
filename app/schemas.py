from typing import Optional, List
from pydantic import BaseModel, Field, validator
from uuid import UUID
from datetime import datetime
from .models import BookStatus


class BookCreate(BaseModel):
    title: str = Field(..., min_length=2)
    author: str = Field(...)
    genre: Optional[str] = None
    pages: Optional[int] = None
    status: Optional[BookStatus] = None

    @validator("genre")
    def genre_not_empty(cls, v):
        if v is not None and v.strip() == "":
            raise ValueError("genre cannot be empty string")
        return v


class BookRead(BaseModel):
    id: UUID
    title: str
    author: str
    genre: Optional[str]
    pages: Optional[int]
    status: BookStatus
    added_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=2)
    author: Optional[str] = None
    genre: Optional[str] = None
    pages: Optional[int] = None
    status: Optional[BookStatus] = None

    @validator("genre")
    def genre_not_empty(cls, v):
        if v is not None and v.strip() == "":
            raise ValueError("genre cannot be empty string")
        return v


class ReadingProgressCreate(BaseModel):
    book_id: UUID
    pages_read: int = Field(..., gt=0)
    date: Optional[datetime] = None
    notes: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True


class ReadingProgressRead(BaseModel):
    id: int
    book_id: UUID
    pages_read: int
    date: datetime
    notes: Optional[str]

    class Config:
        orm_mode = True


class BatchStatusUpdate(BaseModel):
    filter_author: Optional[str] = None
    filter_genre: Optional[str] = None
    filter_status: Optional[BookStatus] = None
    new_status: BookStatus


class DeleteFilter(BaseModel):
    author: Optional[str] = None
    genre: Optional[str] = None
    status: Optional[BookStatus] = None


class PaginatedBooks(BaseModel):
    items: List[BookRead]
    total: int
    page: int
    page_size: int

    class Config:
        orm_mode = True
