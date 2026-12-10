from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class AssignmentCreateRequest(BaseModel):
    department_id: str
    assignee_id: Optional[str] = None
    notes: Optional[str] = Field(default=None, max_length=1000)


class AssignmentOut(BaseModel):
    id: str
    report_id: str
    department_id: str
    assignee_id: Optional[str]
    status: str
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
