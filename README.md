# CampusFix — Smart Campus Operating System for JNNCE Shivamogga

**Tagline:** *One Campus. One Platform. Smarter JNNCE.*

CampusFix is a full-stack, role-based, AI-ready Smart Campus Operating System built for **Jawaharlal Nehru New College of Engineering (JNNCE), Shivamogga, Karnataka, India**.

## Architecture

- **Frontend:** React 18, TypeScript, Tailwind CSS, Lucide Icons, Recharts, PWA-ready (`manifest.webmanifest`)
- **Backend:** Python, FastAPI, SQLAlchemy 2.0, Pydantic, JWT + RBAC (`student`, `faculty`, `maintenance`, `admin`)
- **Database:** PostgreSQL (`pgvector/pgvector:pg16` in Docker) with SQLite local dev fallback
- **AI Services:** Modular `ai_service.py` for RAG-grounded CampusFix AI, Complaint Intelligence (auto-categorization, priority, duplicate detection), Computer Vision suggestions, and Admin NL Analytics.

## Quick Start (Local Development)

### 1. Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

### 3. Docker Compose (PostgreSQL + Backend + Frontend)
```bash
docker-compose up --build
```

## Demo Accounts (Dev/Testing Only)
- **Student:** `student.demo@jnnce.ac.in` / `CampusFix@2026`
- **Faculty:** `faculty.demo@jnnce.ac.in` / `CampusFix@2026`
- **Maintenance:** `staff.demo@jnnce.ac.in` / `CampusFix@2026`
- **Admin:** `admin.demo@jnnce.ac.in` / `CampusFix@2026`
