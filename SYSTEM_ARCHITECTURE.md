# AnZym Multi-Robot System Architecture & Dataflow

This document provides a technical specification of the multi-robot control architecture, telemetry synchronization, video streaming pipelines, and template configuration system across the **AnZym Multi-Robot Fleet Ecosystem**.

---

## 1. Fleet System Architecture

```text
                                       +-----------------------------------------+
                                       |          GCS Web User Interface         |
                                       |  (React 18, TypeScript, Tailwind, Vite) |
                                       |  - Dashboard: Fleet cards & Telemetry   |
                                       |  - MapCanvas: 2D/3D Grid, TF, LaserScan |
                                       |  - WebRTC/MJPEG Video Player            |
                                       |  - Topic Inspector & Command Router     |
                                       +--------------------+--------------------+
                                                            |
                                        WebSocket: /ws/fleet| HTTP REST: /api/v1/robots
                                                            |
                                       +--------------------v--------------------+
                                       |          FastAPI Backend Service        |
                                       |  - ROSbridgeManager (Async WebSocket)   |
                                       |  - TelemetryService (Broadcast & State) |
                                       |  - TemplateManager (YAML Platform Engine|
                                       |  - Persistence: Postgres / InfluxDB     |
                                       +----+---------------+---------------+----+
                                            |               |               |
             +------------------------------+               |               +------------------------------+
             |                                              |                                              |
      WebSocket JSON                                 WebSocket JSON                                 micro-ROS UDP
      ws://192.168.8.162:9090                        ws://192.168.8.246:9090                        udp://192.168.8.x:8888
             |                                              |                                              |
+------------v-----------------------------+   +------------v-----------------------------+   +------------v-----------------------------+
|        ROSOrin Ackermann Robot           |   |       AnZym Green (ROSMaster X3)         |   |         AnZym Zumo Micro-Bot             |
|                                          |   |                                          |   |                                          |
| - Compute: Jetson Orin (Ubuntu 24.04)    |   | - Compute: Jetson Orin (Ubuntu 20.04/22) |   | - Microcontroller: Arduino UNO R4 WiFi   |
| - ROS: ROS 2 Jazzy Jalisco               |   | - ROS: ROS 2 Humble Hawksbill            |   | - Core: Renesas RA4M1 + ESP32-S3         |
| - Controller: STM32 Baseboard            |   | - Kinematics: 4WD Mecanum + 6-DOF Arm    |   | - Driver: TI DRV8835 Dual Motor          |
| - Kinematics: Ackermann Steering + DC    |   | - Driver: `anzym_green_driver`           |   | - Transport: micro-ROS UDP Agent         |
| - Sensors: LD19 LIDAR, Deptrum 930 Depth |   | - Sensors: YDLidar TG30, Astra Pro Plus  |   | - Telemetry: Battery mV, Left/Right PWM  |
| - Streaming: web_video_server (MJPEG)    |   | - Streaming: MediaMTX WebRTC + Foxglove  |   | - Protocol: Packed 32-bit Int32          |
+------------------------------------------+   +------------------------------------------+   +------------------------------------------+
```

---

## 2. Teleoperation & Safety Control Matrix

### Kinematic Models & Velocity Topics

| Platform | Kinematic Type | Linear DOFs | Angular DOFs | Primary Cmd Topic | Fallback Watchdog |
|---|---|---|---|---|---|
| **`anzym_rosorin`** | Ackermann Steering | `linear.x` (Drive) | `angular.z` (Steer Servo) | `/gcs/cmd_vel` ➔ `/controller/cmd_vel` | 2.0s zero-twist timeout |
| **`anzym_x3_plus` / `anzym_green`** | 4WD Mecanum Holonomic | `linear.x` (Drive), `linear.y` (Strafe) | `angular.z` (Yaw Turn) | `/gcs/cmd_vel` ➔ `/cmd_vel` | 2.0s auto-revert to `LOCAL` |
| **`anzym_zumo`** | Differential Tracked | Throttle (-255 to 255) | Steering (-255 to 255) | `/cmd_vel` (`std_msgs/Int32`) | 2.0s onboard motor brake |

### Teleop Mode Switcher Logic (`teleop_mode_switcher`)
```text
  [Local Joystick Node]  ───► /cmd_vel_local ──┐
                                               ▼
                                      ┌──────────────────┐
  [GCS Web Gamepad (WS)] ───► /gcs/cmd_vel ──►│Mode: LOCAL / GCS │──► /cmd_vel ──► Hardware Motor Driver
                                      │ Watchdog: 2.0s   │
                                      └──────────────────┘
                                               │
                                               ▼
                                     /teleop_mode_status (Published to GCS)
```

---

## 3. Video Streaming Architecture

The fleet supports both low-latency WebRTC and universally compatible HTTP MJPEG streams:

### 1. WebRTC WHEP (Primary for AnZym Green)
- **Engine**: MediaMTX (RTSP/WebRTC Gateway)
- **Signaling / Endpoint**: `http://192.168.8.246:8889/robot_cam/whep`
- **Protocol**: WHEP (WebRTC HTTP Egress Protocol)
- **Latency**: `< 200 ms`
- **Frontend Player**: `WebRTCPlayer.tsx` in GCS Dashboard.

### 2. HTTP MJPEG (Primary for ROSOrin / Fallback for Green)
- **Engine**: `web_video_server` ROS 2 package
- **Endpoint**: `http://<robot_ip>:8080/stream?topic=<image_topic>`
- **Topics**:
  - ROSOrin: `/depth_cam/rgb0/image_raw`
  - AnZym Green: `/camera/color/image_raw`

---

## 4. Dynamic Platform Template System

Platform definitions are specified declaratively in YAML to allow seamless onboarding of new robot platforms:

```text
backend/templates/
├── baseline/
│   └── default_robot.yaml      # Universal fields (id, name, battery, odom, cmd_vel)
├── platforms/
│   ├── anzym_rosorin.yaml      # Ackermann Jetson Orin AMR
│   ├── anzym_x3_plus.yaml      # 4WD Mecanum + 6-DOF Arm AMR
│   ├── anzym_x3.yaml           # 4WD Mecanum AMR
│   └── anzym_zumo.yaml         # Pololu Zumo micro-ROS
└── plugins/
    ├── gamepad_teleop.yaml     # Gamepad mapping & axes
    ├── lidar_2d_3d.yaml        # LIDAR & Pointcloud config
    ├── video_webrtc.yaml       # WebRTC WHEP endpoints
    └── foxglove_visualizer.yaml# Foxglove 3D websocket link
```

### Template Resolution Flow:
1. `TemplateManager` reads the platform YAML.
2. Inherits and validates baseline fields from `default_robot.yaml`.
3. Attaches recommended plugins based on platform sensors and hardware capabilities.
4. Supplies instantiated configuration to frontend UI cards, telemetry charts, video players, and teleop controllers.

---

## 5. Autonomous Navigation (Nav2) & Action Cancellation Dataflow

```text
                                       +-----------------------------------------+
                                       |          GCS Web Map Canvas             |
                                       |  - User clicks waypoint on 2D Grid      |
                                       |  - "Return Home" Button: (0, 0, 0)      |
                                       |  - "Cancel Goal" Button: Abort Action   |
                                       +--------------------+--------------------+
                                                            |
                                        REST: /api/robots/{id}/goal | /cancel_goal
                                                            |
                                       +--------------------v--------------------+
                                       |          FastAPI GCS Backend            |
                                       +--------------------+--------------------+
                                                            |
                                        WebSocket (rosbridge JSON :9090)
                                                            |
                   +────────────────────────────────────────┼────────────────────────────────────────┐
                   │ (Goal Pose Dispatch)                   │ (Goal Cancel Request)                  │ (Zero Vel Safety)
                   ▼                                        ▼                                        ▼
    Topic: /goal_pose                        Service: /navigate_to_pose/_action/cancel_goal   Topic: /cmd_vel
    geometry_msgs/PoseStamped                action_msgs/srv/CancelGoal (UUID: 00..00)        geometry_msgs/Twist (0,0)
                   │                                        │                                        │
                   ▼                                        ▼                                        ▼
       +───────────────────────────────────────────────────────────────────────────────────────────────────+
       |                                   Nav2 Stack (Humble / Jazzy)                                     |
       |                                                                                                   |
       |  ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐    ┌─────────────────────┐  |
       |  │  BT Navigator    │───►│  Planner Server  │───►│Controller Server │───►│  Velocity Smoother  │  |
       |  │ (Action Server)  │    │  (NavFn / Global)│    │(RPP Ackermann or │    │  (Jerk/Accel Limit) │  |
       |  └──────────────────┘    └──────────────────┘    │ DWB 3-DOF Strafe)│    └──────────┬──────────┘  |
       |            ▲                                     └──────────────────┘               │             |
       |            │                                                                        ▼             |
       |  ┌─────────┴────────┐                                                        /cmd_vel_nav         |
       |  │Lifecycle Manager/│                                                               │             |
       |  │Orchestrator      │                                                               ▼             |
       |  └──────────────────┘                                                    ┌─────────────────────┐  |
       |                                                                          │teleop_mode_switcher │  |
       |                                                                          └──────────┬──────────┘  |
       +─────────────────────────────────────────────────────────────────────────────────────┼─────────────+
                                                                                             │
                                            ┌────────────────────────────────────────────────┴────────────────────────┐
                                            ▼                                                                         ▼
                                   [ROSOrin Ackermann]                                                        [AnZym Green Mecanum]
                                   /controller/cmd_vel                                                        /cmd_vel
                                            │                                                                         │
                                   +--------v----------+                                                     +--------v----------+
                                   | STM32 Baseboard   |                                                     | Yahboom STM32     |
                                   | (Steer + Throttle)|                                                     | (4x Mecanum PWM)  |
                                   +-------------------+                                                     +-------------------+
```

