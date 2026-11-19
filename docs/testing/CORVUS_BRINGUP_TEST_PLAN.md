# Corvus bring-up test plan

Robot: corvus (HiWonder ROSOrin, Ackermann), 192.168.8.162. GCS: http://localhost:5173 on cortex.
Covers the changes from the 2026-11-19 review (`docs/reviews/2026-11-19_corvus_mapping_and_gcs_review.md`):
scan normalizer, EKF odometry with gyro, standard yaw-rate `cmd_vel`, latched e-stop, 0.5 s command
timeout, Foxglove, and the GCS revamp.

Interactive checklist: generated from this file by `tools/testplan/build_checklist.py`
(results are stored per test; link below once published). IDs are permanent: never renumber,
only append.

Checklist page: https://claude.ai/artifact/6UaSFWPb6AAt41E2QpTQhq (results in its store as `results/<id>`)

Conventions:
- `[safety]` marks a safety-critical test. Do every safety test with the **wheels lifted** (robot on a
  box) until the B section has passed.
- Notes fields are for measured values (distances, angles, times).
- "Yaw plot" = the Foxglove mapping layout's plot of gyro / commanded / EKF yaw rate.

## A. Pre-flight (robot stationary)

### A1.1 Bringup service healthy
Steps: `ssh corvus 'systemctl is-active rosorin_bringup; systemctl --failed --no-legend'`
Expect: `active`; no failed units (telemetry_node crash is known, note it if present).

### A1.2 Fixed-size scans
Steps: GCS Topics → `/scan` shows data; on corvus `ros2 topic echo --once --qos-reliability best_effort /scan_fixed --field angle_increment`.
Expect: angle_increment 0.012566 (2π/500); lidar points visible on the GCS map.

### A1.3 Gyro bias learned
Steps: leave the robot still 5 s after boot; watch the yaw plot.
Expect: gyro trace sits at 0 ± 0.002 rad/s at rest. Record: resting value.

### A1.4 EKF owns odometry
Steps: on corvus `ros2 topic info -v /odom | grep 'Node name'`.
Expect: publisher `ekf_filter_node`. Over 30 s at rest the GCS pose does not drift (< 0.5°).

### A1.5 Foxglove connects
Steps: GCS → Foxglove 3D → Open in Foxglove desktop; import the downloaded layout.
Expect: 3D view shows scan and robot; yaw plot and e-stop readout update.

### A1.6 GCS shows robot and camera
Steps: open the GCS.
Expect: header says Backend connected and RosOrin-Alpha online; camera panel Live; pose and battery shown.

## B. Safety chain (wheels lifted)

### B1.1 GCS E-STOP button latches [safety]
Steps: click E-STOP in the GCS header.
Expect: red banner "E-STOP LATCHED"; fleet row shows E-STOP; robot buzzes 3×; on corvus `/emergency_stop_state` is true.

### B1.2 Space shortcut latches [safety]
Steps: release, then press Space in the GCS (not in a text field).
Expect: same as B1.1.

### B1.3 Latched e-stop blocks the joystick [safety]
Steps: with the e-stop latched, push the robot joystick fully forward and steer.
Expect: wheels and steering servo do not move.

### B1.4 Release needs a deliberate action [safety]
Steps: click Release… in the banner; confirm.
Expect: banner clears; joystick drives the wheels again; mode shows Robot joystick.

### B1.5 Joystick loss stops the motors [safety]
Steps: hold the stick forward (wheels spinning), then switch the gamepad off or pull its receiver.
Expect: wheels stop within about 0.5 s. Record: approximate stop time.

### B1.6 GCS link loss stops the robot [safety]
Steps: GCS → Control → GCS gamepad; drive the wheels with a gamepad on cortex; close the browser tab while moving.
Expect: wheels stop within 2 s; robot buzzes twice; mode returns to Robot joystick.

### B1.7 Robot joystick overrides the GCS [safety]
Steps: drive with the GCS gamepad, then move the robot's own joystick.
Expect: control switches to the robot joystick immediately (mode shows Robot joystick).

### B1.8 E-stop from ROS [safety]
Steps: on corvus `ros2 topic pub --once /emergency_stop std_msgs/msg/Bool "{data: true}"`, then try the joystick, then publish `false`.
Expect: latched while true (joystick blocked); drives after false.

### B1.9 Joystick works first time after a reboot [safety]
Steps: reboot corvus; once the OLED shows the IP, drive the wheels with the joystick without restarting anything.
Expect: wheels respond. (On 2026-11-19 the joystick did nothing after boot until the service was restarted.)

## C. Kinematics and odometry

### C1.1 Gyro sign
Steps: robot on the floor, not driving. Turn it by hand a quarter turn counter-clockwise (seen from above). Watch the yaw plot.
Expect: gyro trace goes positive. Record: peak value.

### C1.2 Straight forward
Steps: half stick forward for about 2 s.
Expect: both rear wheels forward, steering centred; GCS pose x increases.

### C1.3 Left turn signs agree
Steps: drive slowly forward with the steering stick held left.
Expect: robot turns left; in the yaw plot gyro, commanded and EKF are all positive.

### C1.4 Steering while stopped turns the wheels, not the pose
Steps: stopped, swing the steering stick fully left and right, then let go.
Expect: front wheels follow the stick (left stick = wheels left) and centre on release; rear wheels stay still; GCS heading stays constant.

### C1.5 Reverse with steering
Steps: reverse slowly with the steering held left.
Expect: robot backs in an arc; GCS arrow rotates the same way as the real robot.

### C1.6 Distance calibration
Steps: mark the floor; drive straight about 2 m; measure with a tape; compare with GCS pose change.
Expect: within 5 %. Record: measured m / GCS m (feeds `linear_correction_factor`).

### C1.7 Heading after a full loop
Steps: drive one full circle back to the start orientation (use a floor mark).
Expect: GCS heading returns within 10° of the start. Record: error in degrees.

## D. Mapping

### D1.1 Start SLAM
Steps: on corvus `ros2 launch bringup slam_mapping.launch.py`.
Expect: GCS toolbar shows Map (no longer "none") within a few seconds.

### D1.2 No dropped scans
Steps: after driving 30 s, `grep -c "range readings, expected" <slam log or terminal output>`.
Expect: 0.

### D1.3 Office loop
Steps: half stick or less, wide turns, along all walls, back to the start; pause briefly after each turn.
Expect: walls drawn once (no doubled or rotated copies); room closes on return.

### D1.4 Map quality review
Steps: compare the map with the room (door, desks).
Expect: shapes and proportions match. Record: anything misplaced.

### D1.5 Save the map
Steps: `ros2 run nav2_map_server map_saver_cli -f ~/anzym_robot_ws/maps/office --ros-args -p save_map_timeout:=10000.0`
Expect: `office.pgm` and `office.yaml` written.

### D1.6 Save the pose graph
Steps: `ros2 service call /slam_toolbox/serialize_map slam_toolbox/srv/SerializePoseGraph "{filename: '/home/pcarff/anzym_robot_ws/maps/office'}"`
Expect: `office.posegraph` and `office.data` written.

## E. GCS

### E1.1 Light and dark themes
Steps: header theme button cycles System → Light → Dark.
Expect: every panel readable in both; map colours follow.

### E1.2 Nav goal needs an explicit mode
Steps: in Pan mode click-drag on the map; then switch to Nav goal and press-drag-release.
Expect: Pan never sends a goal; Nav goal mode draws the arrow and sends one goal on release. (Only with Nav2 running for motion; otherwise check the goal marker.)

### E1.3 Camera pause
Steps: camera panel pause button.
Expect: video stops (Paused); resume brings it back.

### E1.4 Topic inspector handles big messages
Steps: Topics → /map while SLAM runs.
Expect: long arrays shown as "… N more"; the page stays responsive.

### E1.5 Errors are shown, never faked
Steps: Add robot with host `10.255.255.1`.
Expect: robot is not shown as ONLINE; status follows the backend (OFFLINE).
