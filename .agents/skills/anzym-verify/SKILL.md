---
name: anzym-verify
description: Run full sanity check and automated test suite across all AnZym Multi-Robot System subsystems (FastAPI backend, React frontend, ROS 2 packages, and platform templates). Use when completing an agent task or verifying workspace health.
---

# AnZym Ecosystem Verification Skill

Use this procedure to verify all components of the AnZym Robot System.

## Automated Master Verification
Run the unified test runner:
```bash
./scripts/verify_workspace.sh
```

## Step-by-Step Subsystem Verification

### 1. GCS Backend (Pytest & Ruff)
```bash
cd /Workspaces/AnZym_Robot_System/anzym_gcs_ws/backend
.venv/bin/pytest app/tests
.venv/bin/ruff check app
```

### 2. GCS Frontend (Vitest & Vite Build)
```bash
cd /Workspaces/AnZym_Robot_System/anzym_gcs_ws/frontend
npm test -- --run
npm run build
```

### 3. Template Validation
Verify that all platform templates in `anzym_gcs_ws/backend/templates/platforms/` parse cleanly and match the schema.

### 4. ROS 2 Packages
In `anzym_green` or `anzym_rosorin`:
```bash
colcon build --symlink-install
```
