# MILO Multi-Robot Fleet Ecosystem (`MILO_Robot_System` / `AnZym_Robot_System`)

Welcome to the **MILO Multi-Robot Fleet Ecosystem** (formerly AnZym), a unified robotics platform integrating autonomous mobile robots (AMRs), articulated robotic arms, micro-ROS edge devices, and a full-stack Web Ground Control Station (GCS).
**M.I.L.O.** = **M**achine **I**ntelligence **L**iaison **O**fficer.

```text
+-----------------------------------------------------------------------------------+
|                            MILO GROUND CONTROL STATION                            |
|                 (React 18 / TypeScript / Vite / Tailwind / Foxglove 3D)           |
|                               http://localhost:5173                               |
+-----------------------------------------+-----------------------------------------+
                                          | WebSocket (/ws/fleet) & REST API
+-----------------------------------------v-----------------------------------------+
|                               FASTAPI BACKEND SERVICE                             |
|          (ROSbridgeManager, TelemetryService, TemplateManager, Postgres/Redis)    |
|                               http://localhost:8000                               |
+---+--------------------+--------------------+--------------------+----------------+
    |                    |                    |                    |
    | rosbridge (9090)   | rosbridge (9090)   | micro-ROS UDP (8888)| WebRTC / MJPEG
+---v------------------+ +v------------------+ +v------------------+ +v--------------+
|     ROSOrin AMR      | |   AnZym Green      | |    AnZym Zumo    | | Media Streams  |
|  Ackermann Chassis   | |  4WD Mecanum AMR   | | Pololu Zumo 1.2  | |  MediaMTX      |
|  STM32 + Jetson Orin | |  6-DOF Arm + Jetson| |  Arduino UNO R4  | |  web_video     |
|  ROS 2 Jazzy (24.04) | |  ROS 2 Humble      | |  micro-ROS C++   | |  Foxglove (8765|
|  Nav2 + TEB Planner  | |  Nav2 + DWB Strafe | |                  | |                |
+----------------------+ +--------------------+ +------------------+ +---------------+
```

---

## 📂 Subsystems Overview

The `AnZym_Robot_System` workspace contains 4 interconnected subsystems:

| Subsystem | Directory | Repository / Remote | Description | Tech Stack |
|---|---|---|---|---|
| **Ground Control Station** | [`anzym_gcs_ws/`](anzym_gcs_ws/) | [`pcarff/anzym_gcs`](https://github.com/pcarff/anzym_gcs) | Full-stack fleet management UI, multi-robot telemetry, 2D/3D map canvas, WebRTC/MJPEG video, web gamepad teleop, template engine. | React 18, Vite, FastAPI, PostgreSQL, Redis, InfluxDB, MinIO |
| **AnZym Green** | [`anzym_green/`](anzym_green/) | [`pcarff/anzym_green`](https://github.com/pcarff/anzym_green) | Yahboom ROSMaster X3 Plus 4WD Mecanum AMR + 6-DOF Robotic Arm, Astra Pro Plus depth camera, YDLidar TG30, Nav2 DWB strafe stack, MediaMTX WebRTC. | ROS 2 Humble, CycloneDDS (Domain 42), Nav2 DWB Planner, MediaMTX |
| **ROSOrin AMR** | [`anzym_rosorin/`](anzym_rosorin/) | [`pcarff/rosorin_anzym`](https://github.com/pcarff/rosorin_anzym) | HiWonder ROSOrin Ackermann robot running ROS 2 Jazzy on Ubuntu 24.04 LTS with STM32 controller, LD19 LIDAR, Aurora 930 3D Depth Camera, Nav2 TEB planner. | ROS 2 Jazzy, STM32 Serial, Deptrum C++ Driver, LD19 C++, Nav2 TEB |
| **AnZym Zumo** | [`anzym_zumo/`](anzym_zumo/) | [`pcarff/anzym_zumo`](https://github.com/pcarff/anzym_zumo) | Micro-ROS Arduino UNO R4 WiFi robot on Pololu Zumo Shield v1.2 with packed 32-bit motor protocol, live battery telemetry, failsafe watchdog. | micro-ROS C++, Arduino CLI, Renesas RA4M1, ESP32-S3 |

---

## 🌐 Network & Telemetry Matrix

| Host / Node | Role | IP / Hostname | Key Ports & Endpoints |
|---|---|---|---|
| **Workstation (GCS)** | Fleet Ground Control | `192.168.8.100` (dynamic) | Frontend: `5173`, Backend: `8000`, Postgres: `5432`, Redis: `6379`, InfluxDB: `8086`, MinIO: `9000` |
| **AnZym Green** (`x3`) | 4WD Mecanum + 6-DOF Arm | `192.168.8.246` | rosbridge: `9090`, Foxglove: `8765`, WebRTC WHEP: `8889`, MJPEG: `8080`, Nav2: `/navigate_to_pose` |
| **ROSOrin** (`rosorin`) | Ackermann Drive AMR | `192.168.8.162` | rosbridge: `9090`, MJPEG: `8080`, STM32 Serial: `/dev/ttyACM0`, LIDAR: `/dev/lidar`, Nav2: `/navigate_to_pose` |
| **AnZym Zumo** | micro-ROS Edge Bot | DHCP (`192.168.8.x`) | micro-ROS Agent UDP: `8888`, `/cmd_vel` (`std_msgs/Int32`), `/zt` (`std_msgs/Float32MultiArray`) |

---

## 🚀 Subsystem Quickstarts

### 1. Launching Ground Control Station (`anzym_gcs_ws`)
```bash
cd /media/pcarff/Workspaces/AnZym_Robot_System/anzym_gcs_ws
./start_gcs.sh
```
* Access the web dashboard at `http://localhost:5173`.
* Backend API docs available at `http://localhost:8000/docs`.
* To stop all services: `./shutdown_gcs.sh`.

### 2. Operating AnZym Green (`anzym_green`)
```bash
cd /media/pcarff/Workspaces/AnZym_Robot_System/anzym_green

# Deploy code modifications to robot
./manage_workspace.sh deploy

# Check robot background service
./manage_workspace.sh status

# Restart the robot background service
./manage_workspace.sh restart

# Launch workstation visualization & local joystick
./scripts/start_workstation.sh
```

### 3. Operating ROSOrin Ackermann Robot (`anzym_rosorin`)
```bash
cd /media/pcarff/Workspaces/AnZym_Robot_System/anzym_rosorin

# Deploy active packages (src/) and compile on robot
./manage_workspace.sh deploy

# Check robot service status
./manage_workspace.sh status

# Launch workstation RViz2 visualization
./scripts/launch_workstation_viz.sh
```

### 4. Flashing & Operating AnZym Zumo (`anzym_zumo`)
```bash
cd /media/pcarff/Workspaces/AnZym_Robot_System/anzym_zumo

# Start the micro-ROS Agent
docker run -d --name anzym-zumo-microros --restart always --net=host microros/micro-ros-agent:humble udp4 --port 8888

# Launch local joystick teleop
ros2 launch motor_py_pkg zumo_joystick.launch.py
```
