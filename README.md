# LetsFixUP AI

**India-wide Civic and Environmental Intelligence Platform** (Architecture Blueprint v1.0)

LetsFixUP AI enables citizens to report public infrastructure and environmental issues with photographic evidence and geolocation, assists municipal/authorized teams with AI-powered triage (image classification, multilingual English/Tamil/Hindi NLP, geospatial duplicate candidate detection, and explainable priority scoring), and provides transparent, auditable resolution tracking.

> **Scope Guardrail:** LetsFixUP complements official civic channels. It does not imply that a complaint has been officially filed with a government body unless an authorized integration exists and confirms successful submission.

## Architecture Overview

- **Modular Monolith Backend (`backend/`)**: FastAPI + SQLAlchemy + GeoAlchemy2 + Alembic + PostgreSQL/PostGIS.
- **Asynchronous AI Workers (`backend/app/workers/`)**: Celery + Redis executing image analysis, multilingual NLP, PostGIS + semantic duplicate detection, explainable priority rules, and spatial anomaly detection.
- **Mobile-First Citizen PWA & Authority/Analytics/Admin Web (`frontend/`)**: React 18 + TypeScript + Vite + TanStack Query + Zustand + React Hook Form + Zod + Leaflet + Recharts.
- **Infrastructure (`infrastructure/`)**: Docker Compose with PostGIS 16-3.4, Redis 7, MinIO S3-compatible object storage, API, Worker, and Frontend services.

## Quick Start (Local Development)

### 1. Start Infrastructure (PostgreSQL + PostGIS, Redis, MinIO)
```bash
cp .env.example .env
docker compose -f infrastructure/docker-compose.yml up -d db redis minio
```

### 2. Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```
API docs available at `http://127.0.0.1:8000/docs` and health check at `http://127.0.0.1:8000/health`.

### 3. Background AI Worker (Optional in separate terminal)
```bash
cd backend
source .venv/bin/activate
celery -A app.workers.celery_app.celery_app worker --loglevel=info
```
*(Note: When `APP_ENV=development` and Redis is offline, the API gracefully executes the AI pipeline inline so local testing works out of the box.)*

### 4. Frontend PWA Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.
