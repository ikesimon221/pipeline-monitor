from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.segment import Segment
from app.models.reading import Reading
from app.schemas.reading import ReadingOut
from app.services.simulator import generate_reading
from app.services.anomaly import check_reading

router = APIRouter(prefix="/status", tags=["status"])

# A new reading is made only if the latest one is older than this
NEW_READING_AFTER_SECONDS = 5

@router.get("/", response_model=List[ReadingOut])
def get_status(db: Session = Depends(get_db)):
    latest_readings = []
    now = datetime.now(timezone.utc)

    for segment in db.query(Segment).order_by(Segment.id).all():
        # The newest reading for this segment, if there is one
        latest = (
            db.query(Reading)
            .filter(Reading.segment_id == segment.id)
            .order_by(Reading.created_at.desc())
            .first()
        )

        # Make a new reading if there is none yet, or the last one is too old
        is_old = (
            latest is None
            or (now - latest.created_at).total_seconds() > NEW_READING_AFTER_SECONDS
        )

        if is_old:
            pressure, temperature, flow_rate = generate_reading(segment)
            is_anomaly, _ = check_reading(segment, pressure, temperature, flow_rate)

            latest = Reading(
                segment_id=segment.id,
                pressure=pressure,
                temperature=temperature,
                flow_rate=flow_rate,
                is_anomaly=is_anomaly,
            )
            db.add(latest)
            db.commit()
            db.refresh(latest)  # loads the id and created_at that the database filled in

        latest_readings.append(latest)

    return latest_readings