import io
from PIL import Image


def _make_sample_jpeg() -> bytes:
    img = Image.new("RGB", (120, 120), color=(90, 95, 100))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def test_full_report_media_ai_and_workflow_lifecycle(client):
    # 1. Register citizen
    cit_res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Karthik Subramanian",
            "email": "karthik@example.in",
            "password": "Password123!",
        },
    )
    cit_token = cit_res.json()["access_token"]
    cit_headers = {"Authorization": f"Bearer {cit_token}"}

    # 2. Submit report (returns 202 Accepted)
    create_res = client.post(
        "/api/v1/reports",
        headers={**cit_headers, "Idempotency-Key": "idem-report-001"},
        json={
            "category": "road_infrastructure",
            "title": "Deep pothole near school gate on Anna Salai",
            "description": "Large water-filled pothole near school entrance causing traffic danger.",
            "latitude": 13.0418,
            "longitude": 80.2341,
            "address": "Teynampet, Chennai",
        },
    )
    assert create_res.status_code == 202
    report = create_res.json()
    report_id = report["id"]
    assert report["status"] == "submitted"
    assert report["priority_score"] > 0

    # 3. Upload validated image (EXIF stripped)
    media_res = client.post(
        f"/api/v1/reports/{report_id}/media",
        headers=cit_headers,
        files={"file": ("pothole.jpg", _make_sample_jpeg(), "image/jpeg")},
    )
    assert media_res.status_code == 201
    assert media_res.json()["signed_url"].startswith("/api/v1/media/object/")

    # 4. Inspect AI predictions
    ai_res = client.get(f"/api/v1/reports/{report_id}/ai", headers=cit_headers)
    assert ai_res.status_code == 200
    preds = ai_res.json()["predictions"]
    assert len(preds) >= 4

    # 5. Authority logs in and transitions workflow
    auth_res = client.post(
        "/api/v1/auth/login",
        json={"email": "authority@letsfixup.in", "password": "CivicOps#2026"},
    )
    auth_token = auth_res.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {auth_token}"}

    t1 = client.patch(
        f"/api/v1/reports/{report_id}/status",
        headers=auth_headers,
        json={"new_status": "under_review", "note": "Verified location and photo evidence."},
    )
    assert t1.status_code == 200
    assert t1.json()["status"] == "under_review"

    # 6. Nearby PostGIS/Haversine search
    nearby = client.get(
        "/api/v1/geo/nearby?lat=13.0420&lng=80.2340&radius_meters=500",
        headers=cit_headers,
    )
    assert nearby.status_code == 200
    assert any(r["id"] == report_id for r in nearby.json())


def test_citizen_can_delete_own_submitted_report(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Meera Nair",
            "email": "meera@example.in",
            "password": "Password123!",
        },
    )
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    created = client.post(
        "/api/v1/reports",
        headers=headers,
        json={
            "category": "waste_sanitation",
            "title": "Overflowing garbage bin near park",
            "description": "Garbage bin overflowing onto sidewalk for two days.",
            "latitude": 13.0521,
            "longitude": 80.2412,
        },
    )
    assert created.status_code == 202
    rid = created.json()["id"]

    del_res = client.delete(f"/api/v1/reports/{rid}", headers=headers)
    assert del_res.status_code == 204

    get_res = client.get(f"/api/v1/reports/{rid}", headers=headers)
    assert get_res.status_code == 404
