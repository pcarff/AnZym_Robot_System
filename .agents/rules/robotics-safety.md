# Robotics Safety & Hardware Guardrails

1. **Velocity Limits & Topic Isolation**:
   - Mecanum: Linear velocities bounded to `±1.0 m/s`, Angular `±2.5 rad/s`.
   - Ackermann: Steering angle bounded to `±0.785 rad` (`±45°`).
   - Zumo: Packed PWM speeds bounded to `[-255, 255]`.
2. **Watchdog Timers**:
   - Any node publishing to actuators MUST implement a 2.0s zero-velocity heartbeat failsafe.
   - If communication is lost, all motors must default to coast/brake.
3. **Hardware Ports & Interfaces**:
   - STM32 Controller: `/dev/ttyACM0` at 115200 baud.
   - LIDAR serial devices: `/dev/lidar` or `/dev/ydlidar`.
   - Video streaming ports: 8080 (MJPEG) and 8889 (WebRTC).
