# LetsFixUP AI — System Architecture (v1.0)

## 1. Architectural Pattern
LetsFixUP AI adopts a **modular monolith** for core HTTP API operations paired with **independently scalable Celery background workers** for compute-bound AI/ML inference and spatial similarity matching.

## 2. Core Modules
1. **Authentication & RBAC**: Argon2id password hashing, short-lived JWT access tokens, refresh tokens, role-based (`citizen`, `authority`, `analyst`, `admin`) and organization-scoped permissions.
2. **Report & Media Management**: Idempotent report ingestion (`202 Accepted`), magic-byte image validation, EXIF metadata stripping, private object-storage keys, and short-lived signed URLs.
3. **Transactional Outbox & AI Orchestration**: Reliable queuing of AI inference jobs (`queued -> processing -> succeeded / needs_review / failed`) with versioned predictions and human-in-the-loop review gates.
4. **Geospatial Intelligence**: PostGIS `Geography(Point, 4326)` with GIST spatial indexes for radius queries, ward/service-area polygon intersections, and spatial grid hotspot aggregations.
5. **Auditable Workflow Engine**: Strict state machine transitions (`submitted -> under_review -> assigned -> in_progress -> resolved -> reopened`, plus `rejected`) persisted in an append-only `status_events` and `audit_events` ledger.
