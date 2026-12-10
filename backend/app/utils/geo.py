import math
from typing import Tuple


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def grid_cell_id(lat: float, lon: float, step: float = 0.01) -> Tuple[str, float, float]:
    lat_idx = math.floor(lat / step)
    lon_idx = math.floor(lon / step)
    center_lat = round((lat_idx + 0.5) * step, 5)
    center_lng = round((lon_idx + 0.5) * step, 5)
    return f"cell_{lat_idx}_{lon_idx}", center_lat, center_lng
