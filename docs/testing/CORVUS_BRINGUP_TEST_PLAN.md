# Corvus bring-up test plan

Robot: corvus (HiWonder ROSOrin, Ackermann), 192.168.8.162. GCS: http://localhost:5173 on cortex.
Covers the changes from the 2026-11-19 review (`docs/reviews/2026-11-19_corvus_mapping_and_gcs_review.md`):
scan normalizer, EKF odometry with gyro, standard yaw-rate `cmd_vel`, latched e-stop, 0.5 s command
timeout, Foxglove, the GCS revamp, and autonomous navigation (section F).

Since 2026-11-20 maps, lidar, nav goals and pose estimates are in Foxglove desktop, not the GCS.

Interactive checklist: generated from this file by `tools/testplan/build_checklist.py`
(results are stored per test; link below once published). IDs are permanent: never renumber,
only append.

Checklist page: https://claude.ai/artifact/6UaSFWPb6AAt41E2QpTQhq (results in its store as `results/<id>`)

Operating guide (how to map, navigate, extend a map; dimensions to measure): `docs/operations/CORVUS_MAPPING_AND_NAVIGATION.md`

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
Steps: on corvus `ros2 topic echo --once --qos-reliability best_effort /scan_fixed --field angle_increment`.
Expect: angle_increment 0.012566 (2π/500); lidar points visible in Foxglove's 3D panel.

### A1.3 Gyro bias learned
Steps: leave the robot still 5 s after boot; watch the yaw plot.
Expect: gyro trace sits at 0 ± 0.002 rad/s at rest. Record: resting value.

### A1.4 EKF owns odometry
Steps: on corvus `ros2 topic info -v /odom | grep 'Node name'`.
Expect: publisher `ekf_filter_node`. Over 30 s at rest the GCS pose does not drift (< 0.5°).

### A1.5 Foxglove connects
Steps: GCS → Map & navigation (Foxglove) → Open in Foxglove desktop; download the mapping layout and import it (Layouts → Import from file).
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

### C1.8 Robot outline and lidar offset
Steps: measure M1–M5 from the operating guide (robot dimensions section). Then park the front bumper 0.20 m from a flat wall and look at the Foxglove navigation layout; repeat side-on.
Expect: yellow outline 0.18 m from the red wall dots at the front and at the side. Record: M1–M5 and both gaps.

## D. Mapping

### D1.1 Start SLAM
Steps: on corvus `ros2 launch bringup slam_mapping.launch.py`.
Expect: Foxglove (mapping layout) shows the map growing within a few seconds.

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
Steps: `~/anzym_robot_ws/scripts/save_map.sh office` (or by hand: `ros2 run nav2_map_server map_saver_cli -f ~/anzym_robot_ws/maps/office --ros-args -p save_map_timeout:=10000.0`)
Expect: `office.pgm` and `office.yaml` written.

### D1.6 Save the pose graph
Steps: `ros2 service call /slam_toolbox/serialize_map slam_toolbox/srv/SerializePoseGraph "{filename: '/home/pcarff/anzym_robot_ws/maps/office'}"`
Expect: `office.posegraph` and `office.data` written.

### D1.7 Extend the saved map while navigating
Steps: note the robot pose (`ros2 topic echo --once /amcl_pose`), stop navigation, then `ros2 launch bringup navigation.launch.py slam:=true posegraph:=/home/pcarff/anzym_robot_ws/maps/office start_pose:="x,y,yaw"`. In Foxglove send goals into grey (unknown) edges of the map, a short step at a time.
Expect: the existing map appears straight away with the scan on its walls (2026-11-21 standstill check: 97 % of points within 5 cm); new areas are added as the robot drives; old walls do not double.

### D1.8 Save the extended map
Steps: `~/anzym_robot_ws/scripts/save_map.sh office`, then restart navigation without slam.
Expect: new `office.*` written, previous version in `maps/backup/`; AMCL localises on the larger map. Record: new map size.

## E. GCS

### E1.1 Light and dark themes
Steps: header theme button cycles System → Light → Dark.
Expect: every panel readable in both; map colours follow.

### E1.2 Retired: GCS nav goal
Steps: none. The GCS map and nav-goal tool were removed on 2026-11-20 (Foxglove does this; see F1.2).
Expect: mark Skip.

### E1.3 Camera pause
Steps: camera panel pause button.
Expect: video stops (Paused); resume brings it back.

### E1.4 Retired: GCS topic inspector
Steps: none. The GCS topic inspector was removed on 2026-11-20 (use Foxglove's Raw Messages panel).
Expect: mark Skip.

### E1.5 Errors are shown, never faked
Steps: Add robot with host `10.255.255.1`.
Expect: robot is not shown as ONLINE; status follows the backend (OFFLINE).

### E1.6 GCS shows navigation status
Steps: with navigation running, send a goal in Foxglove and watch the GCS robot panel.
Expect: Navigation reads "driving to goal", then "goal reached" (or "gave up (aborted)" if it fails); updates within about 1 s.

## F. Navigation (Foxglove)

Setup: bringup running; on corvus `~/anzym_robot_ws/scripts/navigate.sh` (stop with
`~/anzym_robot_ws/scripts/stop_navigation.sh`). Foxglove desktop on `ws://192.168.8.162:8765` with the
navigation layout (GCS → Map & navigation → Navigation layout). Robot on the floor, e-stop released,
robot joystick in reach.

### F1.1 Pose estimate
Steps: in the 3D panel choose Publish pose estimate; click where the robot is and drag the way it faces.
Expect: the laser scan snaps onto the map walls within a few seconds; GCS pose readout says (map).

### F1.2 Nav goal reaches the target
Steps: Publish pose (nav goal) to a free spot 1–2 m away, drag for the heading.
Expect: blue plan appears; robot drives there and stops; nav status reads 4 (succeeded). Record: final error in cm and degrees.

### F1.3 Joystick overrides navigation [safety]
Steps: send a goal; while the robot drives, move the robot joystick.
Expect: joystick takes control at once; the robot stops when the stick is released.

### F1.4 Foxglove E-STOP stops navigation [safety]
Steps: send a goal; while driving press E-STOP in the layout; wait 5 s; press Release with the joystick in hand.
Expect: robot stops immediately and GCS shows E-STOP LATCHED. Record: whether the robot resumed the old goal after Release (Nav2 keeps the goal while latched).

### F1.5 Obstacle in the path
Steps: send a goal; step into the robot's path about 1 m ahead.
Expect: robot slows and stops before contact (collision monitor), then replans or backs up once you move.

### F1.6 Unreachable goal fails cleanly
Steps: send a goal inside a wall or outside the map.
Expect: no motion; nav status reads 6 (aborted) within about 30 s.

### F1.7 Multi-point turn [safety]
Steps: put the robot facing a wall about 0.8 m away and send a goal behind it (heading opposite to now), with the joystick in hand.
Expect: plan shows forward and reverse segments; robot stops, steers the other way, reverses slowly (≤ 0.2 m/s), stops, steers back and continues; no contact. Record: number of direction changes.

## G. Maps and missions in the GCS

Setup: GCS → Maps & missions tab. The robot runs map_manager and mission_executor (bringup).

### G1.1 Maps listed
Steps: open the tab.
Expect: saved maps with size, mission count and save time; header shows the current mode; the selected map image appears with the robot arrow when navigating on it.

### G1.2 Navigate from the GCS
Steps: press Navigate on a map; set the pose in Foxglove.
Expect: header "Navigating on <map>" within about 30 s; map marked active; GCS pose reads (map).

### G1.3 New map and save from the GCS
Steps: New map; drive a small loop; type a new name; Save map; then Navigate on it.
Expect: the new map appears in the list; navigation runs on it.

### G1.4 Extend from the GCS
Steps: Navigate on office, set the pose, press Extend; check the scan in Foxglove; drive into a grey area; Save map (name office).
Expect: map grows in the list (size or save time changes); old files in maps/backup on the robot.

### G1.5 Delete a map
Steps: delete a test map with the trash icon (not the active one).
Expect: it leaves the list; its files are in maps/backup on the robot.

### G1.6 Create and save a mission
Steps: New mission; add 3 waypoints with Add waypoint (drag headings); set operations photo, wait 0, command beep; Save.
Expect: mission listed with 3 waypoints; still there after reloading the page.

### G1.7 Run a mission [safety]
Steps: navigating on the map with the pose set, joystick in hand: Run.
Expect: robot visits waypoints in order; photo thumbnail appears; at the wait-0 waypoint it waits until Continue; buzzer beeps at the command waypoint; state ends "done".

### G1.8 Pause, resume, cancel [safety]
Steps: run a mission; Pause while driving; Resume; then Cancel.
Expect: robot stops within about 1 s on Pause; Resume drives to the same waypoint again; Cancel stops it and the state reads cancelled.

### G1.9 Failed waypoint
Steps: edit a mission so one waypoint is inside an obstacle; run it.
Expect: after two attempts the state is "failed" with a reason; Skip continues with the next waypoint; Retry tries again.


### G1.10 Navigate resumes where the robot was
Steps: navigate on a map, set the pose once, drive a few metres and stop; wait 10 s; Stop; Navigate on the same map again without moving the robot.
Expect: the red scan sits on the map walls without Publish pose estimate; the Navigate result says "Starting at the pose saved …". Record: offset of the scan from the walls.

### G1.11 Find me after being moved
Steps: while navigating, carry the robot 2–3 m to a different room; press Find me in the GCS; drive a few metres straight, then a turn.
Expect: within about 5 m of driving the scan settles onto the walls and the robot arrow is in the right room. Record: metres driven until it settled, and whether it picked the right room.
