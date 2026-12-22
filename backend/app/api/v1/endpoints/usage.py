from fastapi import APIRouter, Query

from app.db.usage import get_usage

router = APIRouter(prefix="/usage", tags=["Usage"])


@router.get("/")
def usage_history(limit: int = Query(default=20, ge=1, le=100)):
    return get_usage(limit)
