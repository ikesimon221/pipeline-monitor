from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.segment import Segment
from app.models.reading import Reading
from app.schemas.reading import ReadingOut

router = APIRouter(prefix="/segments", tags=["readings"])

@router.get("/{segment_id}/readings", response_model=List[ReadingOut])
def get_readings(
    segment_id: int,
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    # Check the segment exists, so a wrong id gets a clear error and not an empty list
    segment = db.query(Segment).filter(Segment.id == segment_id).first()
    if segment is None:
        raise HTTPException(status_code=404, detail="Segment not found")

    # The newest readings first, up to the limit
    return (
        db.query(Reading)
        .filter(Reading.segment_id == segment_id)
        .order_by(Reading.created_at.desc())
        .limit(limit)
        .all()
    )