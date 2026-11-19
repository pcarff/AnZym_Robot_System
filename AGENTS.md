# AGENTS.md — MILO Multi-Robot System Agent Guidelines & System Prompt

Welcome, autonomous agent! This repository is the **MILO Multi-Robot Fleet Ecosystem** (formerly AnZym), containing 4 distinct subsystems coordinating mobile robots, robotic arms, micro-ROS edge devices, and a centralized web Ground Control Station (GCS).
**M.I.L.O.** = **M**achine **I**ntelligence **L**iaison **O**fficer.

---

## 🏛️ Repository Structure & Subsystems

| Subsystem | Directory | Tech Stack | Primary Responsibilities |
|---|---|---|---|
| **Ground Control Station** | `anzym_gcs_ws/` | FastAPI, React 18, TypeScript, Vite, PostgreSQL, Redis, InfluxDB, MinIO | Fleet dashboard, multi-robot telemetry, 2D/3D map canvas, WebRTC/MJPEG video, gamepad teleop, template engine. |
| **AnZym Green** | `anzym_green/` | ROS 2 Humble, CycloneDDS (Domain 42), Python, C++, Nav2 DWB, MediaMTX | Yahboom ROSMaster X3 Plus 4WD Mecanum AMR + 6-DOF Robotic Arm, Astra Pro Plus depth cam, YDLidar TG30. |
| **ROSOrin AMR** | `anzym_rosorin/` | ROS 2 Jazzy, Ubuntu 24.04 LTS, STM32 C++, Deptrum C++, LD19 LIDAR, Nav2 TEB | HiWonder ROSOrin Ackermann robot, STM32 baseboard motor controller, Aurora 930 3D camera. |
| **AnZym Zumo** | `anzym_zumo/` | micro-ROS C++, Arduino CLI, Renesas RA4M1 + ESP32-S3 | Pololu Zumo 1.2 micro-bot, packed 32-bit motor protocol, live battery telemetry, failsafe watchdog. |

---

## 🔄 Autonomous Agentic Loop Workflow (2026 Paradigm)

When operating autonomously in this codebase, execute through the 4-phase loop:

```text
+-------------------+      +--------------------+      +--------------------+      +--------------------+
|  1. PLANNER       | ---> |  2. EXECUTOR       | ---> |  3. VERIFIER       | ---> |  4. EVALUATOR      |
|  - Read rules     |      |  - Isolated branch |      |  - Run test suite  |      |  - Review diffs    |
|  - Check context  |      |  - Precise edits   |      |  - Run type checks |      |  - Confirm goals   |
|  - Plan changes   |      |  - Keep comments   |      |  - Verify builds   |      |  - Clean worktrees |
+-------------------+      +--------------------+      +--------------------+      +--------------------+
```

### 1. Planner Phase
- Read the relevant subsystem's `AGENTS.md` and documentation before editing.
- Inspect current state using read-only tools (`grep_search`, `find_by_name`, `view_file`).
- Formulate a clear, testable goal with verification criteria.

### 2. Executor Phase
- Make minimal, targeted modifications.
- Preserve existing comments, docstrings, and license headers.
- Never write destructive commands without verification.
- Use `git worktree` when executing parallel tasks.

### 3. Verifier Phase (Mandatory)
Run verification commands before concluding any task:
- **Full Workspace Sanity**: `./scripts/verify_workspace.sh`
- **Backend Tests**: `cd anzym_gcs_ws/backend && .venv/bin/pytest app/tests`
- **Frontend Tests & Build**: `cd anzym_gcs_ws/frontend && npm test -- --run && npm run build`
- **Backend Linting**: `cd anzym_gcs_ws/backend && .venv/bin/ruff check app`

### 4. Evaluator Phase
- Audit git diffs.
- Confirm all tests pass with zero regressions.
- Ensure teleop safety limits, topic names, and baud rates match hardware specifications.

---

## 🛡️ Robotics Safety & System Guardrails

1. **Kinematic Topic Separation**:
   - Mecanum (`anzym_green`): Linear X, Linear Y (strafe), Angular Z on `/cmd_vel` or `/gcs/cmd_vel`.
   - Ackermann (`anzym_rosorin`): standard `Twist` — Linear X (m/s) and Angular Z (**yaw rate, rad/s**; the drive node converts to steering with `atan(L·ω/v)`; at v = 0 a yaw rate only pre-positions the steering). Sources `/controller/cmd_vel_local` (joystick), `/gcs/cmd_vel` (GCS), `/cmd_vel` (Nav2) are arbitrated by `teleop_mode_switcher`, the only publisher of `/controller/cmd_vel`.
   - Micro-ROS (`anzym_zumo`): Packed 32-bit integer `(Steering << 16) | (Throttle & 0xFFFF)` on `/cmd_vel` (`std_msgs/Int32`).
2. **Watchdog Timeout**: All teleop nodes must maintain a 2.0s zero-velocity timeout to avoid runaway robots. On ROSOrin the drive node also stops the motors if `/controller/cmd_vel` is silent for 0.5 s, so command sources must stream while moving.
2a. **E-stop (ROSOrin)**: latched in `teleop_mode_switcher`. Engage: `std_msgs/Bool true` on `/emergency_stop` or `SetBool` service `/emergency_stop`; state on `/emergency_stop_state`. Only an explicit `false` releases it. GCS: `POST /api/robots/{id}/e-stop` (200 only when the robot confirms) and `/e-stop/release`.
3. **No Direct Hardware Commands in Production**: Never bypass rosbridge filtering or safety switchers when driving hardware.

---

## 🌐 Network & Port Matrix

- **Backend API**: `http://localhost:8000` (Docs: `http://localhost:8000/docs`)
- **Frontend Dashboard**: `http://localhost:5173`
- **rosbridge WebSocket**: `ws://<robot_ip>:9090` (Allowed topics restricted to telemetry/cmd_vel; streaming binary video is blocked)
- **WebRTC WHEP**: `http://192.168.8.246:8889/robot_cam/whep`
- **MJPEG Streams**: `http://<robot_ip>:8080/stream?topic=<image_topic>`
- **micro-ROS Agent UDP**: `udp://<workstation_ip>:8888`
