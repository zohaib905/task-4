from fastapi import APIRouter, Depends, BackgroundTasks
from sqlmodel import Session
from ..database import get_engine, get_session
from ..crud import compute_analytics

router = APIRouter(prefix="/analytics", tags=["analytics"])


def get_db():
    with get_session(get_engine()) as session:
        yield session


def _compute(session: Session):
    compute_analytics(session)


@router.get("/")
def get_analytics(background_tasks: BackgroundTasks, session: Session = Depends(get_db)):
    # Trigger background computation and return the latest cached value
    background_tasks.add_task(_compute, session)
    # After scheduling, fetch latest cache (may be None on first run)
    from ..models import AnalyticsCache
    cache = session.get(AnalyticsCache, 1)
    if not cache:
        # If nothing cached yet, compute synchronously
        cache = compute_analytics(session)
    return cache
