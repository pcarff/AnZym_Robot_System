---
name: anzym-ros
description: Building, testing, and deploying ROS 2 nodes for AnZym Green (Humble, Mecanum + Arm) and ROSOrin (Jazzy, Ackermann).
---

# ROS 2 Subsystems Skill

## Target Platforms
- **AnZym Green**: ROS 2 Humble on Ubuntu 20.04/22.04 (Jetson Orin), CycloneDDS (Domain 42), Nav2 DWB strafe planner.
- **ROSOrin**: ROS 2 Jazzy on Ubuntu 24.04 (Jetson Orin), STM32 controller, LD19 LIDAR, Nav2 TEB planner.

## Standard Colcon Build & Check
```bash
# In anzym_green/ or anzym_rosorin/
colcon build --symlink-install
```

## Robot Service Management
```bash
# In anzym_green/ or anzym_rosorin/
./manage_workspace.sh status
./manage_workspace.sh restart
./manage_workspace.sh deploy
```
