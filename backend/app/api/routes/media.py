import uuid
from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, is_privileged_user
from app.core.security import generate_signed_media_url, verify_signed_media_url
from app.db.database import get_db
from app.models.audit_event import AuditEvent
from app.models.report import Report
from app.models.report_media import ReportMedia
from app.models.user import User
from app.schemas.report import ReportMediaOut
from app.services.storage_service import storage_service
from app.utils.validators import validate_and_strip_exif_image
from app.workers.tasks import enqueue_report_ai_pipeline

router = APIRouter(tags=["Media Management"])


@router.post("/reports/{report_id}/media", response_model=ReportMediaOut, status_code=status.HTTP_201_CREATED)
async def upload_report_media(
    report_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    if report.reporter_id != current_user.id and not is_privileged_user(db, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to attach media to this report.")

    raw_bytes = await file.read()
    try:
        clean_bytes, mime_type, checksum, safe_meta = validate_and_strip_exif_image(raw_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    ext = "jpg" if mime_type == "image/jpeg" else "png" if mime_type == "image/png" else "webp"
    object_key = f"reports/{report.id}/{uuid.uuid4()}.{ext}"
    storage_service.put_bytes(object_key, clean_bytes, mime_type)

    media = ReportMedia(
        report_id=report.id,
        object_key=object_key,
        media_type=mime_type,
        checksum=checksum,
        media_metadata=safe_meta,
    )
    db.add(media)
    db.add(
        AuditEvent(
            actor_id=current_user.id,
            action="report.media_uploaded",
            entity_type="report_media",
            entity_id=report.id,
            audit_metadata={"object_key": object_key, "checksum": checksum},
        )
    )
    db.commit()
    db.refresh(media)

    # Re-run AI image classification now that validated image evidence is attached
    enqueue_report_ai_pipeline(db, report.id)

    return ReportMediaOut(
        id=media.id,
        object_key=media.object_key,
        media_type=media.media_type,
        checksum=media.checksum,
        signed_url=generate_signed_media_url(media.object_key),
        created_at=media.created_at,
    )


@router.get("/media/object/{object_key:path}")
def fetch_signed_media_object(
    object_key: str,
    expires: int = Query(...),
    sig: str = Query(...),
):
    if not verify_signed_media_url(object_key, expires, sig):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid or expired signed media URL.")

    data = storage_service.get_bytes(object_key)
    if data is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media object not found.")

    media_type = "image/jpeg"
    if object_key.endswith(".png"):
        media_type = "image/png"
    elif object_key.endswith(".webp"):
        media_type = "image/webp"

    return Response(content=data, media_type=media_type)
