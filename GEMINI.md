# GEMINI.md — Repository Instructions for Gemini / Antigravity Agent

This repository manages the **MILO Multi-Robot Fleet Ecosystem** (formerly AnZym).
**M.I.L.O.** = **M**achine **I**ntelligence **L**iaison **O**fficer.

### Subsystems
1. **`anzym_gcs_ws/`**: Ground Control Station (FastAPI + React 18 / Vite / TypeScript / Tailwind)
2. **`anzym_green/`**: ROS 2 Humble Yahboom ROSMaster X3 Plus 4WD Mecanum AMR + 6-DOF Arm
3. **`anzym_rosorin/`**: ROS 2 Jazzy HiWonder ROSOrin Ackermann Robot
4. **`anzym_zumo/`**: micro-ROS Arduino UNO R4 WiFi Pololu Zumo 1.2

### Development & Verification Rules
- Run `./scripts/verify_workspace.sh` to test the full system.
- In `anzym_gcs_ws/frontend`: Run `npm test -- --run` and `npm run build`.
- In `anzym_gcs_ws/backend`: Run `.venv/bin/pytest app/tests` and `.venv/bin/ruff check app`.
- Maintain safety protocols: 2.0s watchdog timeouts on velocity commands, proper kinematic topic routing.
