from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AIJobOut(BaseModel):
    id: str
    task_type: str
    status: str
    attempts: int
    model_version: str
    error_code: Optional[str] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AIPredictionOut(BaseModel):
    id: str
    task_type: str
    output: Dict[str, Any]
    confidence: float
    model_version: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ReportAIResponse(BaseModel):
    report_id: str
    ai_processing_state: str
    jobs: List[AIJobOut]
    predictions: List[AIPredictionOut]


class DuplicateCandidateOut(BaseModel):
    id: str
    report_id: str
    candidate_report_id: str
    candidate_title: Optional[str] = None
    candidate_status: Optional[str] = None
    score: float
    explanation: Dict[str, Any]
    review_state: str
    created_at: datetime


class DuplicateReviewRequest(BaseModel):
    candidate_id: str
    decision: str = Field(..., pattern="^(confirmed|rejected)$")
