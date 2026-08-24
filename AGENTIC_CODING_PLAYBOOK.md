# 📘 AnZym Autonomous Agentic Loop & AI Engineering Playbook (2026)

Welcome to the **AnZym Multi-Robot Autonomous Agent Architecture**. This playbook documents the setup, execution lifecycle, verification pipelines, and parallel isolation strategies for orchestrating autonomous AI agent loops across the ecosystem.

---

## 🏛️ Ecosystem Overview

```text
+-----------------------------------------------------------------------------------+
|                           ANZYM GROUND CONTROL STATION                            |
|                     (React 18 / TypeScript / Vite / Vitest / Tailwind)            |
|                               http://localhost:5173                               |
+-----------------------------------------+-----------------------------------------+
                                          | WebSocket (/ws/fleet) & REST API
+-----------------------------------------v-----------------------------------------+
|                               FASTAPI BACKEND SERVICE                             |
|             (TemplateManager, ROSbridgeManager, Pytest, PostgreSQL, Redis)        |
|                               http://localhost:8000                               |
+---+--------------------+--------------------+--------------------+----------------+
    |                    |                    |                    |
    | rosbridge (9090)   | rosbridge (9090)   | micro-ROS UDP (8888)| WebRTC / MJPEG
+---v------------------+ +v------------------+ +v------------------+ +v--------------+
|     ROSOrin AMR      | |   AnZym Green      | |    AnZym Zumo    | | Media Streams  |
|  Ackermann Chassis   | |  4WD Mecanum AMR   | | Pololu Zumo 1.2  | |  MediaMTX      |
|  ROS 2 Jazzy         | |  ROS 2 Humble      | |  Arduino UNO R4  | |  web_video     |
|  TEB Local Planner   | |  DWB Strafe Stack  | |  micro-ROS C++   | |  Foxglove 3D   |
+----------------------+ +--------------------+ +------------------+ +---------------+
```

---

## 🔄 The 4-Phase Autonomous Agent Loop

```text
+-------------------+      +--------------------+      +--------------------+      +--------------------+
|  1. PLANNER       | ---> |  2. EXECUTOR       | ---> |  3. VERIFIER       | ---> |  4. EVALUATOR      |
|  - Read rules     |      |  - Isolated branch |      |  - Run test suite  |      |  - Review diffs    |
|  - Check context  |      |  - Precise edits   |      |  - Run type checks |      |  - Confirm goals   |
|  - Plan changes   |      |  - Keep comments   |      |  - Verify builds   |      |  - Clean worktrees |
+-------------------+      +--------------------+      +--------------------+      +--------------------+
```

### Phase Breakdown

1. **Planner Agent**:
   - Inspects target subsystem's `AGENTS.md`, `README.md`, and relevant source code.
   - Assesses dependencies, topic contracts, and safety limits.
   - Generates an actionable, minimal-impact modification plan.

2. **Executor Agent**:
   - Spins up a dedicated git worktree if executing in parallel.
   - Makes surgical edits preserving existing comments, docstrings, and license headers.
   - Adheres to repository coding standards.

3. **Verifier / Tester Agent**:
   - Executes automated unit tests, type checkers, and linters:
     - **Full Workspace**: `./scripts/verify_workspace.sh`
     - **Backend Pytest**: `cd anzym_gcs_ws/backend && .venv/bin/pytest app/tests`
     - **Frontend Vitest & Build**: `cd anzym_gcs_ws/frontend && npm test -- --run && npm run build`
     - **Backend Lint**: `cd anzym_gcs_ws/backend && .venv/bin/ruff check app`
     - **ROS 2 Build**: `colcon build --symlink-install`

4. **Evaluator / Reviewer Agent**:
   - Audits git diffs for unexpected file modifications.
   - Verifies all 5 system checks pass cleanly with zero regressions.
   - Approves pull requests or merges worktrees.

---

## 🌲 Git Worktree Multi-Agent Parallel Isolation

To run multiple autonomous agents simultaneously (e.g. one implementing a navigation feature while another fixes a telemetry bug), use the worktree isolation manager:

```bash
# List all active worktrees across subsystems
./scripts/manage_worktrees.sh list

# Create a dedicated worktree for an agent task
./scripts/manage_worktrees.sh create anzym_gcs_ws feat/interactive-path-drawing

# Remove worktree after merging
./scripts/manage_worktrees.sh remove anzym_gcs_ws feat/interactive-path-drawing

# Prune stale worktrees
./scripts/manage_worktrees.sh clean
```

---

## ⚡ Autonomous Agent Loop CLI

Run the self-contained agentic orchestrator directly from the terminal:

```bash
# Run full loop against the entire workspace
python3 tools/agentic_loop_runner.py "Verify ecosystem health"

# Target a specific subsystem
python3 tools/agentic_loop_runner.py "Validate backend telemetry schema" --subsystem anzym_gcs_ws
```

---

## 🛡️ Robotics Guardrails & Safety Protocols

1. **Kinematic Topic Integrity**:
   - Mecanum: Holonomic linear X/Y + angular Z on `/gcs/cmd_vel`.
   - Ackermann: Throttle linear X + steering angle angular Z on `/gcs/cmd_vel` ➔ `/controller/cmd_vel`.
   - Micro-ROS: Packed 32-bit `(Steering << 16) | (Throttle & 0xFFFF)` on `/cmd_vel` (`std_msgs/Int32`).
2. **Watchdog Timeout**: 2.0-second auto-brake if command stream interrupts.
3. **No Direct Hardware Commands in Production**: Always route through safety multiplexers.
