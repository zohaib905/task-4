from fastapi import HTTPException

def ensure_positive_pages(pages: int):
    if pages is not None and pages <= 0:
        raise HTTPException(status_code=400, detail="pages must be > 0")
