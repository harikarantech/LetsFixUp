from datetime import datetime, timedelta, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.core.permissions import VALID_ROLES
from app.db.database import get_db
from app.models.audit_event import AuditEvent
from app.models.department import Department
from app.models.organization import Organization, ServiceArea
from app.models.report import Report
from app.models.user import Membership, User
from app.services.storage_service import storage_service
from app.schemas.auth import UserOut

router = APIRouter(tags=["Users & Organizations"])


class OrgCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    organization_type: str = "municipal_corporation"


class DepartmentCreateRequest(BaseModel):
    organization_id: str
    name: str = Field(..., min_length=2, max_length=150)


class ServiceAreaCreateRequest(BaseModel):
    organization_id: str
    name: str = Field(..., min_length=2, max_length=150)
    ward_code: Optional[str] = None


class RoleAssignRequest(BaseModel):
    user_id: str
    organization_id: str
    role: str


@router.get("/organizations")
def list_organizations(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    orgs = db.query(Organization).all()
    return [
        {
            "id": o.id,
            "name": o.name,
            "organization_type": o.organization_type,
            "status": o.status,
            "departments": [{"id": d.id, "name": d.name} for d in o.departments],
            "service_areas": [{"id": s.id, "name": s.name, "ward_code": s.ward_code} for s in o.service_areas],
        }
        for o in orgs
    ]


@router.post("/organizations", status_code=status.HTTP_201_CREATED)
def create_organization(
    payload: OrgCreateRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    org = Organization(name=payload.name.strip(), organization_type=payload.organization_type, status="active")
    db.add(org)
    db.flush()
    db.add(
        AuditEvent(
            actor_id=admin.id,
            action="organization.created",
            entity_type="organization",
            entity_id=org.id,
            audit_metadata={"name": org.name},
        )
    )
    db.commit()
    db.refresh(org)
    return {"id": org.id, "name": org.name, "organization_type": org.organization_type, "status": org.status}


@router.post("/departments", status_code=status.HTTP_201_CREATED)
def create_department(
    payload: DepartmentCreateRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin", "authority")),
):
    dept = Department(organization_id=payload.organization_id, name=payload.name.strip())
    db.add(dept)
    db.commit()
    db.refresh(dept)
    return {"id": dept.id, "organization_id": dept.organization_id, "name": dept.name}


@router.post("/service-areas", status_code=status.HTTP_201_CREATED)
def create_service_area(
    payload: ServiceAreaCreateRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin", "authority")),
):
    area = ServiceArea(
        organization_id=payload.organization_id,
        name=payload.name.strip(),
        ward_code=payload.ward_code,
    )
    db.add(area)
    db.commit()
    db.refresh(area)
    return {"id": area.id, "organization_id": area.organization_id, "name": area.name, "ward_code": area.ward_code}


@router.get("/admin/users", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "authority")),
):
    users = db.query(User).order_by(User.created_at.desc()).limit(200).all()
    return [UserOut.model_validate(u) for u in users]


@router.post("/admin/roles", status_code=status.HTTP_201_CREATED)
def assign_role(
    payload: RoleAssignRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    if payload.role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role: {payload.role}")

    existing = (
        db.query(Membership)
        .filter(
            Membership.user_id == payload.user_id,
            Membership.organization_id == payload.organization_id,
            Membership.role == payload.role,
        )
        .first()
    )
    if existing:
        existing.membership_status = "active"
    else:
        db.add(
            Membership(
                user_id=payload.user_id,
                organization_id=payload.organization_id,
                role=payload.role,
                membership_status="active",
            )
        )
    db.add(
        AuditEvent(
            actor_id=admin.id,
            action="membership.role_assigned",
            entity_type="user",
            entity_id=payload.user_id,
            audit_metadata={"role": payload.role, "organization_id": payload.organization_id},
        )
    )
    db.commit()
    return {"status": "ok", "user_id": payload.user_id, "role": payload.role}


@router.get("/admin/audit-logs")
def get_audit_logs(
    limit: int = 100,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin", "analyst")),
):
    logs = db.query(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(min(limit, 500)).all()
    return [
        {
            "id": l.id,
            "actor_id": l.actor_id,
            "action": l.action,
            "entity_type": l.entity_type,
            "entity_id": l.entity_id,
            "metadata": l.audit_metadata,
            "created_at": l.created_at,
        }
        for l in logs
    ]


@router.post("/admin/purge-old-reports")
def purge_old_reports(
    older_than_days: int = 0,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    cutoff = datetime.now(timezone.utc) - timedelta(days=max(0, older_than_days))
    query = db.query(Report).filter(Report.status.in_(["resolved", "rejected"]))
    if older_than_days > 0:
        query = query.filter(Report.created_at < cutoff)

    targets = query.all()
    deleted_count = len(targets)
    for rep in targets:
        for media_item in rep.media:
            storage_service.delete_bytes(media_item.object_key)
        for ev_item in rep.resolution_evidence:
            storage_service.delete_bytes(ev_item.object_key)
        db.delete(rep)

    db.add(
        AuditEvent(
            actor_id=admin.id,
            action="admin.purged_old_reports",
            entity_type="report",
            entity_id="bulk",
            audit_metadata={"deleted_count": deleted_count, "older_than_days": older_than_days},
        )
    )
    db.commit()
    return {"status": "ok", "deleted_count": deleted_count}
