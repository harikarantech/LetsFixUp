from typing import Any, Dict, List
from pydantic import BaseModel


class CategoryMetric(BaseModel):
    category: str
    count: int


class StatusMetric(BaseModel):
    status: str
    count: int


class DailyTrendPoint(BaseModel):
    date: str
    submitted: int
    resolved: int


class AnalyticsOverviewResponse(BaseModel):
    total_reports: int
    open_reports: int
    resolved_reports: int
    avg_resolution_hours: float
    by_category: List[CategoryMetric]
    by_status: List[StatusMetric]
    daily_trend: List[DailyTrendPoint]


class HotspotCell(BaseModel):
    cell_id: str
    center_lat: float
    center_lng: float
    report_count: int
    dominant_category: str
    avg_priority_score: float
    is_anomaly: bool
    anomaly_z_score: float
