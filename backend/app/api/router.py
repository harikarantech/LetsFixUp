from fastapi import APIRouter
from app.api.routes import (
    ai,
    analytics,
    assignments,
    auth,
    media,
    notifications,
    reports,
    users,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(reports.router)
api_router.include_router(media.router)
api_router.include_router(ai.router)
api_router.include_router(assignments.router)
api_router.include_router(analytics.router)
api_router.include_router(notifications.router)
