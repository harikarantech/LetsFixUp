# LetsFixUP AI — Data Dictionary

- **`users`**: Platform accounts (`id`, `full_name`, `email`, `password_hash`, `account_status`, `created_at`).
- **`organizations`**: Municipal bodies, civic agencies, or NGOs (`id`, `name`, `organization_type`, `status`).
- **`memberships`**: Links users to organizations with RBAC roles (`citizen`, `authority`, `analyst`, `admin`).
- **`departments`**: Operational units within an organization (e.g., Roads & Bridges, Solid Waste Management, Water Supply).
- **`service_areas`**: Administrative wards/zones with PostGIS `Polygon` boundaries (`SRID 4326`).
- **`reports`**: Core civic issue records (`id`, `reporter_id`, `category`, `title`, `description`, `location` `Geography(Point, 4326)`, `address`, `status`, `ai_processing_state`, `priority_score`, `priority_level`).
- **`report_media`**: Private object storage references (`object_key`, `media_type`, `checksum`, `metadata`).
- **`ai_jobs`**: Asynchronous inference execution state (`task_type`, `status`, `attempts`, `model_version`, `error_code`, timestamps).
- **`ai_predictions`**: Versioned AI outputs (`task_type`, `output` JSONB, `confidence`, `model_version`).
- **`duplicate_groups` & `duplicate_candidates`**: Human-reviewed duplicate clusters and similarity scores.
- **`assignments`**: Department and officer case assignments.
- **`status_events`**: Append-only workflow transition history.
- **`resolution_evidence`**: Post-repair photographic proof and citizen/authority verification state.
- **`notifications`**: Multi-channel notification log (`in_app`, `email`, `web_push`).
- **`audit_events`**: Security and governance audit ledger.
