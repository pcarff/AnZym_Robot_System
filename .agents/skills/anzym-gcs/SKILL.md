---
name: anzym-gcs
description: Development, testing, and debugging workflows for the AnZym Ground Control Station (FastAPI backend, React frontend, database services, and rosbridge integration).
---

# AnZym GCS Subsystem Skill

## Architecture Reference
- Frontend: React 18, Vite, TypeScript, TailwindCSS, Zustand (`useFleetStore.ts`), Foxglove Studio 3D Canvas.
- Backend: FastAPI, Python 3.12, Uvicorn, PostgreSQL, Redis, InfluxDB, MinIO.

## Key Procedures

### 1. Run Backend Unit Tests
```bash
cd /Workspaces/AnZym_Robot_System/anzym_gcs_ws/backend
.venv/bin/pytest app/tests
```

### 2. Run Frontend Tests & Compilation
```bash
cd /Workspaces/AnZym_Robot_System/anzym_gcs_ws/frontend
npm test -- --run
npm run build
```

### 3. Check / Start Docker Services
```bash
cd /Workspaces/AnZym_Robot_System/anzym_gcs_ws
docker compose ps
```
