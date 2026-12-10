from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.config import settings
from app.core.permissions import VALID_ROLES
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.db.database import get_db
from app.models.audit_event import AuditEvent
from app.models.organization import Organization
from app.models.user import Membership, User
from app.schemas.auth import (
    RefreshTokenRequest,
    TokenResponse,
    UserLoginRequest,
    UserOut,
    UserRegisterRequest,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _get_or_create_default_org(db: Session) -> Organization:
    org = db.query(Organization).filter(Organization.name == "LetsFixUP Public Network").first()
    if not org:
        org = Organization(
            name="LetsFixUP Public Network",
            organization_type="civic_platform",
            status="active",
        )
        db.add(org)
        db.flush()
    return org


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    role = payload.role if payload.role in VALID_ROLES else "citizen"
    user = User(
        full_name=payload.full_name.strip(),
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        account_status="active",
    )
    db.add(user)
    db.flush()

    default_org = _get_or_create_default_org(db)
    membership = Membership(
        user_id=user.id,
        organization_id=default_org.id,
        role=role,
        membership_status="active",
    )
    db.add(membership)
    db.add(
        AuditEvent(
            actor_id=user.id,
            action="user.registered",
            entity_type="user",
            entity_id=user.id,
            audit_metadata={"role": role},
        )
    )
    db.commit()
    db.refresh(user)

    access_token = create_access_token(user.id, {"roles": [role]})
    refresh_token = create_refresh_token(user.id)
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserOut.model_validate(user),
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if user.account_status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is suspended or inactive.",
        )

    roles = [m.role for m in user.memberships if m.membership_status == "active"] or ["citizen"]
    access_token = create_access_token(user.id, {"roles": roles})
    refresh_token = create_refresh_token(user.id)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserOut.model_validate(user),
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_tokens(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    try:
        claims = decode_token(payload.refresh_token)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    if claims.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token required.")

    user = db.query(User).filter(User.id == claims.get("sub")).first()
    if not user or user.account_status != "active":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid user.")

    roles = [m.role for m in user.memberships if m.membership_status == "active"] or ["citizen"]
    return TokenResponse(
        access_token=create_access_token(user.id, {"roles": roles}),
        refresh_token=create_refresh_token(user.id),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserOut.model_validate(user),
    )


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)
