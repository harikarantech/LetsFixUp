import logging
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.prediction import AIJob, AIPrediction
from app.models.report import OutboxEvent, Report
from app.models.report_media import ReportMedia
from app.services.ai.duplicate_detector import DuplicateDetectorService
from app.services.ai.image_classifier import ImageClassifierService
from app.services.ai.nlp_processor import MultilingualNLPProcessor
from app.services.ai.priority_engine import ExplainablePriorityEngine
from app.services.storage_service import storage_service
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


def execute_report_ai_pipeline(db: Session, report_id: str) -> None:
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        return

    report.ai_processing_state = "processing"
    jobs = {j.task_type: j for j in db.query(AIJob).filter(AIJob.report_id == report_id).all()}

    now = datetime.now(timezone.utc)

    # 1. Image Classification
    img_job = jobs.get("image_classification")
    image_bytes = None
    media_item = db.query(ReportMedia).filter(ReportMedia.report_id == report_id).first()
    if media_item:
        image_bytes = storage_service.get_bytes(media_item.object_key)

    classifier = ImageClassifierService()
    if img_job:
        img_job.status = "processing"
        img_job.attempts += 1
        img_job.started_at = now
    img_out = classifier.classify(image_bytes, report.category, report.description)
    db.add(
        AIPrediction(
            report_id=report.id,
            task_type="image_classification",
            output=img_out,
            confidence=img_out["confidence"],
            model_version=img_out["model_version"],
        )
    )
    if img_job:
        img_job.status = "needs_review" if img_out["needs_human_review"] else "succeeded"
        img_job.output_reference = img_out
        img_job.completed_at = datetime.now(timezone.utc)

    # 2. Multilingual NLP Analysis
    nlp_job = jobs.get("nlp_analysis")
    if nlp_job:
        nlp_job.status = "processing"
        nlp_job.attempts += 1
        nlp_job.started_at = datetime.now(timezone.utc)
    nlp = MultilingualNLPProcessor()
    nlp_out = nlp.analyze(report.title, report.description, report.category)
    db.add(
        AIPrediction(
            report_id=report.id,
            task_type="nlp_analysis",
            output=nlp_out,
            confidence=nlp_out["confidence"],
            model_version=nlp_out["model_version"],
        )
    )
    if nlp_job:
        nlp_job.status = "needs_review" if nlp_out["needs_human_review"] else "succeeded"
        nlp_job.output_reference = nlp_out
        nlp_job.completed_at = datetime.now(timezone.utc)

    # 3. Duplicate Candidate Detection
    dup_job = jobs.get("duplicate_detection")
    if dup_job:
        dup_job.status = "processing"
        dup_job.attempts += 1
        dup_job.started_at = datetime.now(timezone.utc)
    dup_detector = DuplicateDetectorService()
    candidates = dup_detector.find_and_store_candidates(db, report)
    dup_out = {"candidate_count": len(candidates), "candidates": candidates[:5]}
    db.add(
        AIPrediction(
            report_id=report.id,
            task_type="duplicate_detection",
            output=dup_out,
            confidence=candidates[0]["score"] if candidates else 1.0,
            model_version="geo-lexical-v1.0",
        )
    )
    if dup_job:
        dup_job.status = "succeeded"
        dup_job.output_reference = dup_out
        dup_job.completed_at = datetime.now(timezone.utc)

    # 4. Explainable Priority Recommendation
    prio_job = jobs.get("priority_scoring")
    if prio_job:
        prio_job.status = "processing"
        prio_job.attempts += 1
        prio_job.started_at = datetime.now(timezone.utc)
    prio_engine = ExplainablePriorityEngine()
    prio_out = prio_engine.score(
        category=report.category,
        urgency_signals=nlp_out.get("urgency_signals", []),
        duplicate_candidate_count=len(candidates),
        image_confidence=img_out["confidence"],
    )
    db.add(
        AIPrediction(
            report_id=report.id,
            task_type="priority_scoring",
            output=prio_out,
            confidence=0.92,
            model_version=prio_out["rules_version"],
        )
    )
    report.priority_score = prio_out["priority_score"]
    report.priority_level = prio_out["priority_level"]
    if prio_job:
        prio_job.status = "succeeded"
        prio_job.output_reference = prio_out
        prio_job.completed_at = datetime.now(timezone.utc)

    any_review = img_out["needs_human_review"] or nlp_out["needs_human_review"]
    report.ai_processing_state = "needs_review" if any_review else "succeeded"

    # Mark outbox published
    outbox_items = (
        db.query(OutboxEvent)
        .filter(OutboxEvent.aggregate_id == report.id, OutboxEvent.published.is_(False))
        .all()
    )
    for ev in outbox_items:
        ev.published = True

    db.commit()


@celery_app.task(name="process_report_ai_pipeline", bind=True, max_retries=3)
def process_report_ai_pipeline_task(self, report_id: str) -> dict:
    db = SessionLocal()
    try:
        execute_report_ai_pipeline(db, report_id)
        return {"report_id": report_id, "status": "completed"}
    except Exception as exc:
        logger.exception("AI pipeline failed for report %s", report_id)
        raise self.retry(exc=exc, countdown=10)
    finally:
        db.close()


def enqueue_report_ai_pipeline(db: Session, report_id: str) -> None:
    """
    Dispatches report AI processing asynchronously to Celery if broker is reachable;
    falls back to inline execution in local/test environments without Redis.
    """
    try:
        process_report_ai_pipeline_task.apply_async(args=[report_id], retry=False)
    except Exception:
        logger.info("Celery broker unavailable; executing AI pipeline inline for report %s", report_id)
        execute_report_ai_pipeline(db, report_id)
