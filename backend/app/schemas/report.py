from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ReportCreateRequest(BaseModel):
    category: str = Field(..., description="road_infrastructure | waste_sanitation | water | public_utilities | environment | other")
    title: str = Field(..., min_length=4, max_length=200)
    description: str = Field(..., min_length=10, max_length=4000)
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    address: Optional[str] = Field(default=None, max_length=300)
    organization_id: Optional[str] = None
    service_area_id: Optional[str] = None
    consent_granted: bool = Field(default=True)


class ReportMediaOut(BaseModel):
    id: str
    object_key: str
    media_type: str
    checksum: str
    signed_url: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class StatusEventOut(BaseModel):
    id: str
    actor_id: str
    old_status: Optional[str]
    new_status: str
    note: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class ResolutionEvidenceOut(BaseModel):
    id: str
    submitted_by: str
    object_key: str
    signed_url: Optional[str] = None
    notes: Optional[str]
    review_state: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ReportSummaryOut(BaseModel):
    id: str
    category: str
    title: str
    description: str
    latitude: float
    longitude: float
    coordinates_coarsened: bool = False
    address: Optional[str]
    status: str
    ai_processing_state: str
    priority_score: float
    priority_level: str
    distance_meters: Optional[float] = None
    created_at: datetime
    updated_at: datetime


class ReportDetailOut(ReportSummaryOut):
    reporter_id: str
    organization_id: Optional[str]
    service_area_id: Optional[str]
    media: List[ReportMediaOut] = []
    status_events: List[StatusEventOut] = []
    resolution_evidence: List[ResolutionEvidenceOut] = []
    scope_notice: str = (
        "LetsFixUP complements official civic channels and does not imply an official "
        "government complaint filing unless confirmed via an authorized integration."
    )


class StatusUpdateRequest(BaseModel):
    new_status: str
    note: str = Field(..., min_length=3, max_length=1000)


class ResolutionEvidenceRequest(BaseModel):
    object_key: str = Field(..., min_length=3, max_length=512)
    notes: Optional[str] = Field(default=None, max_length=1000)


class VerificationRequest(BaseModel):
    outcome: str = Field(..., pattern="^(verified|disputed)$")
    note: Optional[str] = Field(default=None, max_length=1000)
