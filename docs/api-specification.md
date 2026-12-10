# LetsFixUP AI — REST API Specification (`/api/v1`)

All endpoints return structured JSON responses and consistent error envelopes (`{"error": {"code": "...", "message": "...", "details": ...}}`).

| Method | Endpoint | Auth / Role | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Public | API, PostgreSQL, and PostGIS version check |
| `POST` | `/api/v1/auth/register` | Public | Register a citizen account |
| `POST` | `/api/v1/auth/login` | Public | Authenticate and issue access + refresh tokens |
| `POST` | `/api/v1/auth/refresh` | Public | Rotate refresh token and issue new access token |
| `GET` | `/api/v1/auth/me` | Authenticated | Get current user profile and memberships |
| `POST` | `/api/v1/reports` | Citizen+ | Create civic report (`202 Accepted`, queues AI pipeline) |
| `GET` | `/api/v1/reports` | Authenticated | Paginated report list with category/status/area filters |
| `GET` | `/api/v1/reports/{id}` | Authenticated | Report detail, status timeline, media, and AI status |
| `POST` | `/api/v1/reports/{id}/media` | Reporter / Authority | Upload & validate image evidence (EXIF stripped) |
| `GET` | `/api/v1/reports/{id}/ai` | Authenticated | Retrieve AI job states and versioned predictions |
| `GET` | `/api/v1/reports/{id}/duplicates` | Authority / Analyst | Retrieve ranked duplicate report candidates |
| `POST` | `/api/v1/reports/{id}/duplicate-review` | Authority / Admin | Confirm or reject duplicate candidate grouping |
| `PATCH` | `/api/v1/reports/{id}/status` | Authority / Admin | Transition report status with mandatory audit note |
| `POST` | `/api/v1/reports/{id}/assignments` | Authority / Admin | Assign report to department and field officer |
| `POST` | `/api/v1/reports/{id}/resolution-evidence` | Authority / Admin | Attach post-work resolution photo & notes |
| `POST` | `/api/v1/reports/{id}/verification` | Citizen / Authority | Confirm resolution or dispute & reopen report |
| `GET` | `/api/v1/geo/nearby` | Authenticated | PostGIS radius search around `(lat, lng)` |
| `GET` | `/api/v1/analytics/overview` | Analyst / Authority / Admin | Summary KPIs, category breakdown, SLA metrics |
| `GET` | `/api/v1/analytics/hotspots` | Analyst / Authority / Admin | Spatial grid hotspot density and anomaly alerts |
| `GET` | `/api/v1/notifications` | Authenticated | List user in-app notifications |
