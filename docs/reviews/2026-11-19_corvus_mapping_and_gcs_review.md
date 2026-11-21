# Corvus (ROSOrin) mapping stack and GCS review — 2026-11-19

Scope: why office mapping on corvus (HiWonder ROSOrin, Ackermann, Jetson, ROS 2 Jazzy)
produced unusable maps, compared against HiWonder's reference code
(`~/Workspaces/ROSOrin/src_ros2`), plus a review of the ground station (`anzym_gcs_ws`).

Evidence was gathered live from corvus (192.168.8.162) and by reading code. The source
on corvus is identical to `anzym_rosorin/src` in this repo (verified by full diff).

## Verdict

The maps failed for three compounding reasons, in order of impact:

1. **SLAM discarded ~94 % of lidar scans.** The LD19 driver emits 501–505 points per
   revolution. slam_toolbox (Karto) rejects any scan whose point count differs from the
   first one ("LaserRangeScan contains 503 range readings, expected 501"). In a 10 s
   sample only 4 of 71 scans had 501 points; 896 scans were rejected in one session.
2. **No real odometry.** `/odom` and the `odom→base_footprint` TF are dead reckoning
   from *commanded* velocity — no encoders, no IMU, no laser odometry. HiWonder's design
   fuses `odom_raw` + IMU + rf2o laser odometry in a robot_localization EKF; our bringup
   runs none of it.
3. **`angular.z` was redefined from yaw rate to steering angle** in our fork. This broke
   odometry yaw (fixed today), makes the rear wheels counter-rotate at low speed / full
   lock (tyre scrub = unmodelled slip), and makes the robot incompatible with Nav2,
   which sends yaw rate on `/cmd_vel`.

Lidar mounting is **not** a problem: scan orientation and handedness were checked
against the forward depth camera (0°: lidar 2.33 m vs camera 1.84–2.37 m; +25°: lidar
1.68 m vs camera 1.47 m, mirrored would be 3.49 m). No self-hits under 0.25 m.

## Robot findings

| # | Severity | Finding | Evidence | Fix |
|---|---|---|---|---|
| R1 | Critical | slam_toolbox drops scans with non-501 point counts | SLAM log; `/scan` sample 501:4, 502:22, 503:33, 504:12 | Resample `/scan` to a fixed bin count (small relay node) and point SLAM at it |
| R2 | Critical | Odometry is open-loop commanded velocity only | `odom_publisher_node.py` `cal_odom_fun`; bringup has no EKF/IMU/rf2o | Restore vendor architecture: `odom_raw` → EKF with IMU yaw rate (+ optional rf2o); EKF owns `/odom` and TF |
| R3 | High | `angular.z` semantics changed to steering angle; differential `vr/vl` computed from it | `ackermann.py` vs vendor; inner wheel reverses at v=0.05, δ=0.84 | Return to standard yaw-rate `cmd_vel` (vendor `atan(L·ω/v)`); convert stick→yaw rate in teleop nodes |
| R4 | High | No command timeout in the LOCAL path | `joystick_control` publishes only on stick change; `odom_publisher` holds last command forever | Add a 0.5 s cmd watchdog in `odom_publisher` (AGENTS.md requires ≤2 s) |
| R5 | High | Switcher→odom_publisher delivery failed after boot until service restart | 0 of 23 zero-twists delivered; my CLI publisher delivered | Unresolved. Next: test CycloneDDS (as anzym_green uses), re-test after reboot |
| R6 | Medium | Steering limit inconsistent | Code 48°, AGENTS.md ±0.785 rad (45°), vendor 34° | Measure physical lock; set one value |
| R7 | Medium | IMU unused and uncalibrated; frame_id empty; gyro-x bias 0.158 rad/s | 5 s static sample; gyro-z bias 0.003 rad/s (usable) | Vendor `imu_calib` + complementary filter; set `imu_link` TF (vendor: yaw 1.57) |
| R8 | Medium | SLAM tuned for async with 10-scan buffer | vs vendor: sync node, `minimum_travel_distance 0`, buffer 100 | Use sync mode while mapping |
| R9 | Medium | Missing packages | rf2o, imu_complementary_filter, imu_calib, laser_filters, foxglove_bridge absent; robot_localization present | apt / source install |
| R10 | Low | `linear_correction_factor` 1.00 vs vendor-calibrated 0.94; lidar TF x 0.115 vs vendor 0.011 | launch params | Measure and calibrate |
| R11 | Low | `ROS_DOMAIN_ID=0` default; robot DDS visible to every ROS machine on the LAN | bringup script | Pick a dedicated domain, or restrict DDS to localhost and use bridges |
| R12 | Low | `sync_to_robot.sh` rsyncs `src/` with `--delete` | script | Fine while repo == robot (true today); dangerous once they drift |

Fixed today: odometry now integrates `v·tan(δ)/L` instead of the steering angle
(`odom_publisher_node.py`, original kept on corvus as `*.orig-2026-11-19`). It removes
phantom rotation when steering in place but does not address R1–R3.

## GCS findings

| # | Severity | Finding | Evidence | Fix |
|---|---|---|---|---|
| G1 | Critical | **E-STOP button does nothing** | Frontend POSTs no body; endpoint requires `EStopRequest` → HTTP 422, swallowed by `fetch` | Make body optional; surface errors in UI |
| G2 | Critical | E-stop is not a latch | One zero Twist on `/cmd_vel`; switcher keeps forwarding `/controller/cmd_vel`; `/emergency_stop` service does not exist | Robot-side latched e-stop in the switcher (service + topic), cleared explicitly |
| G3 | High | No authentication; `ALLOWED_ORIGINS=["*"]`; API/WS on 0.0.0.0 | `config.py` | Bind to localhost or add auth before any network exposure |
| G4 | High | ROSOrin template wrong | says differential, Humble, RealSense `/camera/*`; robot is Ackermann, Jazzy, Aurora 930 `/depth_cam/*` | Correct template |
| G5 | High | No map display, no map save | no `/map`/OccupancyGrid handling anywhere | Add OccupancyGrid layer + save-map action, or rely on Foxglove |
| G6 | Medium | GCS_REMOTE flaps back to LOCAL when stick is idle | frontend stops sending after 3 zeros; robot times out at 3 s; bringup log full of mode flips | Send keep-alive zeros at ≥2 Hz while in GCS_REMOTE |
| G7 | Medium | Teleop values not clamped server-side; `angular.z` 0.85 interpreted as steering rad on corvus | `main.py` `/ws/fleet`, `Dashboard.tsx` | Per-template limits enforced in backend |
| G8 | Medium | Backend crashed on fresh install (missing greenlet) | fixed: `sqlalchemy[asyncio]` in `pyproject.toml` | — |
| G9 | Medium | Tests don't cover safety paths | 8 backend (config/templates) + 5 frontend (store) tests, all pass | Tests for e-stop, teleop clamp, watchdog |
| G10 | Low | 33 swallowed exceptions (`BLE001`, `S110`), 133 ruff findings | `ruff check app` | Log instead of `pass` |
| G11 | Low | Watchdog 3.0 s vs required 2.0 s; `HEARTBEAT_TIMEOUT` 10 s | switcher params, `config.py` | Align with AGENTS.md |

## Visualisation: Foxglove vs RViz

RViz on cortex pulls `/scan`, `/tf`, `/map` over DDS across Wi-Fi, which also exposes the
robot's whole DDS graph to the LAN. Recommended: install `ros-jazzy-foxglove-bridge` on
corvus and use Foxglove (already installed on cortex) at `ws://192.168.8.162:8765`. Only
subscribed topics cross the link, it handles `OccupancyGrid`, and the GCS already ships a
Foxglove layout. RViz did not cause the bad maps (SLAM runs on the robot).

## Recommended order of work

1. R1 scan resampler → remap again; expect an immediate, large improvement.
2. G1/G2 working, latched e-stop; R4 command watchdog. (Safety, before more driving.)
3. R2/R7/R9 EKF with IMU yaw rate (vendor `ekf.yaml` as the base); rf2o optional.
4. R3 restore standard `cmd_vel` semantics; update joystick, switcher, GCS teleop together.
5. Foxglove bridge; G4–G7 GCS corrections.
6. R5 DDS delivery investigation; R6/R10 calibration.

## Implementation status (2026-11-19, later the same day)

All five steps were implemented and deployed to corvus; motion-dependent checks are in
`docs/testing/CORVUS_BRINGUP_TEST_PLAN.md` (checklist: https://claude.ai/artifact/6UaSFWPb6AAt41E2QpTQhq).

| Finding | Status | Verified without motion |
|---|---|---|
| R1 scan count | `scan_normalizer` → `/scan_fixed` (500 bins); SLAM configs use it; `slam_mapping.launch.py` (sync) | every scan 500 points |
| R2/R7/R9 odometry | `imu_bias_relay` + robot_localization EKF own `/odom` + TF; imu_link TF from vendor URDF | gyro-z bias 0.003 → 0.00006 rad/s; 8 s at rest: 0 mm, 0.002° |
| R3 cmd_vel semantics | standard yaw rate in `ackermann.py`, `odom_publisher`, `joystick_control`; 45° limit | unit tests (round trip, clamp, no counter-rotating wheels) |
| R4 command timeout | 0.5 s watchdog in `odom_publisher`; joystick streams while deflected | needs motion (B1.5) |
| G1/G2 e-stop | latched in `teleop_mode_switcher` (service + topic + state); GCS confirms with robot | end-to-end from GCS API and from the browser (Space) on the real robot |
| G3 exposure | GCS binds 127.0.0.1 by default; CORS limited | `ss` shows 127.0.0.1:8000/5173 |
| G4 template | Ackermann/Jazzy/Aurora topics, teleop limits | backend test |
| G5 map display | `/map` → GCS map layer; pose composed into map frame; lidar overlay mirroring fixed | render checked with live data |
| G6 keep-alive | 5 Hz zeros while idle in GCS_REMOTE; robot timeout 2.0 s | — |
| G7 clamp | server-side per-template clamp, NaN/inf → 0 | backend tests |
| Foxglove | foxglove_bridge on :8765 in bringup; mapping layout served by GCS | port listening |
| Extra | `broadcast()` calls not awaited (cancel-goal UI update was never sent); MJPEG URL escaping broke the camera; Add/Edit robot faked ONLINE on failure; `set_odom` crash | fixed |

Still open: R5 (post-boot command delivery; re-test B1.9), R6/R10 calibration (C1.6), gyro sign (C1.1),
rf2o laser odometry (optional), telemetry_node crash at startup.

GCS front end was redesigned (steampunk theme retired): semantic light/dark tokens, header e-stop with
Space shortcut and latched banner, map-first layout, themed canvas with follow mode and pan as the default
mouse mode. Backend 18 tests, frontend 7 tests, typecheck and build pass.

## Follow-up 2026-11-20: GCS slimmed down, Foxglove for maps and navigation

The GCS map canvas (map, lidar overlay, nav goal, set pose), the topic inspector, and the backend goal,
initial-pose, cancel-goal and mission endpoints were removed, together with the `/map`, `/scan`,
`/amcl_pose` and path subscriptions. They duplicated Foxglove desktop, which proved more reliable while
navigating (a browser tab went blank during a nav goal). G5 is now served by Foxglove: the GCS links to
it and serves `/api/foxglove/layouts/{navigation,mapping}.json`. The GCS keeps fleet status, camera, teleop,
latched e-stop, diagnostics and a map-frame pose readout.

## Follow-up 2026-11-21: navigation working, map management and missions

- Navigation succeeds on the office map (goals of 2–3 m reached). Fixes: Foxglove layouts
  display the `map` frame (pose estimates in `base_footprint` were ignored by AMCL); real
  31 × 24 cm footprint instead of a 0.20 m circle; turning radius 0.40 → 0.30 m.
- Planner now Reeds-Shepp with RPP reversing (multi-point turns); untested on the floor (F1.7).
- Extend-a-saved-map mode (slam_toolbox from `office.posegraph` + start pose); first session
  saved as `office_ext` (13.1 × 13.3 m vs 11.6 × 12.6 m). Scan alignment at start: 97 % of
  points within 5 cm of the saved walls.
- Robot `map_manager` + `mission_executor`; GCS Maps & missions tab and Navigation status.
- Open: lidar mount offset 0.115 m (ours) vs 0.011 m (vendor) — tape measurements M1–M5 in
  the operating guide; depth camera unused (proposal: point cloud into the local costmap).
