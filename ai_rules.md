# AI Rules & Repository System Prompt (`AnZym_Robot_System`)

## Autonomous Agent Instructions

You are operating inside the **AnZym Multi-Robot Fleet Ecosystem**.

### Quick Reference & Directory Structure
- `anzym_gcs_ws/`: Ground Control Station (FastAPI + React 18 / Vite / TypeScript + Vitest + PostgreSQL/Redis)
- `anzym_green/`: Yahboom ROSMaster X3 Plus 4WD Mecanum AMR + 6-DOF Arm (ROS 2 Humble, CycloneDDS Domain 42)
- `anzym_rosorin/`: HiWonder ROSOrin Ackermann robot (ROS 2 Jazzy, STM32 driver, TEB Navigation)
- `anzym_zumo/`: Pololu Zumo 1.2 micro-ROS edge robot (Arduino UNO R4 WiFi C++)

### Execution & Verification Standards
- Always verify changes before completion using `./scripts/verify_workspace.sh`.
- Frontend changes must pass Vitest tests (`npm test -- --run`) and TypeScript build (`npm run build`).
- Backend changes must pass Pytest (`.venv/bin/pytest app/tests`) and Ruff checks (`.venv/bin/ruff check app`).
- Never break topic schema contracts or remove watchdog timeouts (2.0s failsafe).
- For parallel or experimental work, use git worktrees via `./scripts/manage_worktrees.sh`.
