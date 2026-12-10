from typing import Dict, List, Set

VALID_ROLES: Set[str] = {"citizen", "authority", "analyst", "admin"}

ISSUE_CATEGORIES: Set[str] = {
    "road_infrastructure",
    "waste_sanitation",
    "water",
    "public_utilities",
    "environment",
    "other",
}

REPORT_STATUSES: Set[str] = {
    "submitted",
    "under_review",
    "rejected",
    "assigned",
    "in_progress",
    "resolved",
    "reopened",
}

# Section 8: Report status lifecycle state machine
ALLOWED_STATUS_TRANSITIONS: Dict[str, List[str]] = {
    "submitted": ["under_review"],
    "under_review": ["assigned", "rejected"],
    "assigned": ["in_progress", "under_review"],
    "in_progress": ["resolved", "assigned"],
    "resolved": ["reopened"],
    "reopened": ["under_review", "assigned"],
    "rejected": ["under_review"],
}


def can_transition(current_status: str, target_status: str) -> bool:
    return target_status in ALLOWED_STATUS_TRANSITIONS.get(current_status, [])


def mask_coordinates_for_public(lat: float, lng: float, decimals: int = 3) -> tuple[float, float]:
    """
    Section 10 Privacy Control:
    Coarsen public coordinates (~110m at 3 decimal places) so exact home locations
    are not exposed publicly to unprivileged users.
    """
    return round(lat, decimals), round(lng, decimals)
