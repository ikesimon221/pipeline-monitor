from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.reading import Reading
from app.schemas.reading import ReadingOut

router = APIRouter(prefix="/alerts", tags=["alerts"])

@router.get("/", response_model=List[ReadingOut])
def get_alerts(
    limit: int = Query(20, ge=1, le=200),
    db: Session = Depends(get_db),
):
    # Only readings the detector flagged, newest first
    return (
        db.query(Reading)
        .filter(Reading.is_anomaly.is_(True))
        .order_by(Reading.created_at.desc())
        .limit(limit)
        .all()
    )