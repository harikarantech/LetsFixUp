from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.api.router import api_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.security import hash_password
from app.db.database import check_db_and_postgis, get_db, init_db
from app.db.session import SessionLocal
from app.models.department import Department
from app.models.organization import Organization, ServiceArea
from app.models.user import Membership, User
from app.schemas.common import HealthResponse

setup_logging()


def _seed_initial_data() -> None:
    db = SessionLocal()
    try:
        org = db.query(Organization).filter(Organization.name == "Greater Chennai Civic Authority").first()
        if not org:
            org = Organization(
                name="Greater Chennai Civic Authority",
                organization_type="municipal_corporation",
                status="active",
            )
            db.add(org)
            db.flush()

            for dept_name in [
                "Roads & Bridges",
                "Solid Waste Management",
                "Water Supply & Sewerage",
                "Street Lighting & Electrical",
                "Environmental Enforcement",
            ]:
                db.add(Department(organization_id=org.id, name=dept_name))

            for ward_name, code in [
                ("Zone 9 - Teynampet", "W-09"),
                ("Zone 13 - Adyar", "W-13"),
                ("Zone 5 - Royapuram", "W-05"),
            ]:
                db.add(ServiceArea(organization_id=org.id, name=ward_name, ward_code=code))

        # Seed demo authority/admin user for evaluation if absent
        admin_email = "authority@letsfixup.in"
        if not db.query(User).filter(User.email == admin_email).first():
            admin_user = User(
                full_name="Civic Operations Officer",
                email=admin_email,
                password_hash=hash_password("CivicOps#2026"),
                account_status="active",
            )
            db.add(admin_user)
            db.flush()
            for role in ("admin", "authority", "analyst"):
                db.add(
                    Membership(
                        user_id=admin_user.id,
                        organization_id=org.id,
                        role=role,
                        membership_status="active",
                    )
                )
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    _seed_initial_data()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="India-wide civic and environmental intelligence platform API (v1)",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_envelope(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": f"HTTP_{exc.status_code}",
                "message": exc.detail,
                "details": None,
            }
        },
    )


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check(db: Session = Depends(get_db)):
    ok, spatial_info = check_db_and_postgis(db)
    return HealthResponse(
        status="healthy" if ok else "degraded",
        app=settings.APP_NAME,
        version=settings.APP_VERSION,
        database="connected",
        spatial_engine=spatial_info,
    )


app.include_router(api_router)
