# Corvus: mapping and navigation

How to make a new map, navigate on a saved map, extend a saved map, and run waypoint
missions. Robot: corvus (192.168.8.162). Maps and missions live on the robot in
`~/anzym_robot_ws/maps/` (`<map>.yaml/.pgm/.posegraph/.data`, missions in
`<map>.missions.json`).

**Two ways to do the same things:** the GCS *Maps & missions* tab (buttons, below), or the
scripts on corvus (`ssh corvus`, sections 1–3). Both drive the same robot-side map manager,
so you can mix them.

## In the GCS: Maps & missions tab

Main area → **Maps & missions** (next to Camera).

- **Maps** list: every saved map with size, mission count and save time; *active* marks the
  map in use. The header says what the robot is doing (Navigating on office / Mapping a new
  map / Extending office / Navigation stopped) and the result of the last command.
  - **Navigate**: start navigation on that map. Then set the pose in Foxglove.
  - **Extend**: enabled once you navigate on that map; mapping continues from the current
    pose. Check the scan in Foxglove before driving.
  - **New map**: start a fresh map where the robot stands.
  - **Save map** (while mapping): type a name (or keep the extended map's name) and save.
    Old files of that name go to `maps/backup/`.
  - **Stop**: stop navigation/mapping. **Trash** icon: move a map and its missions to
    `maps/backup/` (not the active one).
- **Missions on <map>**: **New**, then the map toolbar's **Add waypoint**: press where the
  robot should go, drag the direction it should face at the end, release. Repeat. With
  **Select** you can click a waypoint to edit it and drag it to move it; drag empty space to
  pan; scroll to zoom.
  - Per waypoint: name, **Then** (just pass / wait N s, 0 = until you press Continue / take
    photo / run command), heading in degrees, order (arrows), delete.
  - **Save** stores the mission on the robot, next to the map.
  - **Run** (navigation must be running on that map, pose set): the robot drives to each
    waypoint in order and does its operation. The map colours waypoints as it goes
    (blue = working, green = done, red = failed, grey = skipped).
  - **Mission** panel while running: Pause / Resume, Continue (for wait-until-Continue),
    Retry or Skip a failed waypoint, Cancel. Photos appear as thumbnails (click for full
    size). If navigation to a waypoint fails twice the mission stops and waits for you.
- Commands a waypoint can run are defined on the robot in
  `~/anzym_robot_ws/config/mission_commands.yaml` (buzzer patterns or fixed shell commands);
  the GCS can only pick a name from that file. Photos are saved on the robot in
  `~/anzym_robot_ws/mission_photos/<mission>/` (RGB JPEG + depth PNG).

The joystick still overrides everything, and the e-stop stops a mission's motion (the
mission then reports a failed waypoint you can Retry).

### Turning in tight spots

The planner may plan **multi-point turns**: drive forward, stop, steer the other way, reverse,
stop, steer back and continue (like a three-point turn). It prefers forward driving (reverse
costs 30 % more) and reverses at 0.2 m/s at most. The 360° lidar covers the rear.

## Before any of it

1. Robot charged and on; wait until its screen shows the IP. The bringup service starts
   by itself (lidar, odometry, joystick, Foxglove bridge).
2. **GCS** (http://localhost:5173 on cortex): shows the robot online, the e-stop, who has
   control, **Navigation** status and the pose. Keep it open for the e-stop (Space).
3. **Foxglove desktop**: GCS → *Map & navigation (Foxglove)* → *Open in Foxglove desktop*.
   First time only: download the *Navigation layout* there and import it in Foxglove
   (Layouts → Import from file). Use the layout for everything below.
4. Keep the robot joystick in your hand. Moving it always takes over from navigation.

### The Foxglove publish tool

In the 3D panel's top-right toolbar there is one publish button. **Right-click** it to choose
what a click sends; then click-drag-release on the map:

| Choice | Sends | Use |
|---|---|---|
| Publish pose estimate | where the robot is | after `navigate.sh` only |
| Publish pose | a navigation goal | any mode |

Press where the robot is (or should go), drag in the direction it faces (or should end up
facing), release.

### Reading the status

| GCS *Navigation* | Meaning |
|---|---|
| driving to goal | working on it |
| goal reached | done |
| gave up (aborted) | no path; it stopped. Try a nearer goal or an easier heading |
| goal cancelled | a new goal replaced it, or it was cancelled |
| no goal yet | navigation just started, or is not running |

In Foxglove: blue line = planned path, green = the part being followed, yellow rectangle =
the robot's outline used for collision checks, red dots = lidar.

## 1. Navigate on a saved map

```bash
~/anzym_robot_ws/scripts/navigate.sh            # office
~/anzym_robot_ws/scripts/navigate.sh lab        # another saved map
```

Then in Foxglove:

1. **Publish pose estimate** at the robot's real position and heading. Repeat until the red
   dots sit on the map walls. (After a restart the robot assumes it is at the map origin.)
2. **Publish pose** to send a goal. Start with 1–2 m away in open space, end heading roughly
   along the way it will drive.

Driving into grey (unknown) areas works once the lidar has seen them, but nothing is saved.
To grow the map use section 3.

## 2. Start a new map

```bash
~/anzym_robot_ws/scripts/new_map.sh
```

The map starts where the robot stands. Drive slowly: joystick at half stick or less, or
short Foxglove goals. Wide turns, pause after each turn, follow the walls, and come back to
the start to close the loop. Do **not** use *Publish pose estimate*.

Save (pick a name):

```bash
~/anzym_robot_ws/scripts/save_map.sh lab
```

Then navigate on it with `navigate.sh lab`.

## 3. Extend a saved map

1. `navigate.sh office`, set the pose in Foxglove until the scan sits on the walls.
2. Switch to mapping from that pose:

   ```bash
   ~/anzym_robot_ws/scripts/extend_map.sh office
   ```

   It reads the robot's current pose and restarts navigation with mapping on top of
   `office`. (If you know the pose, `extend_map.sh office 3.15,-1.65,0.05`; `0,0,0` only
   if the robot is exactly where the original mapping started.)
3. **Check in Foxglove that the red scan still sits on the walls** before driving. If it
   does not, the start pose was wrong: stop (`stop_navigation.sh`) and go back to step 1.
   Driving with a wrong pose corrupts the map.
4. Send short goals toward the grey edges, or drive by joystick. New areas appear as you go.
5. Save over the old map (the old files move to `maps/backup/`):

   ```bash
   ~/anzym_robot_ws/scripts/save_map.sh office
   ```

6. `navigate.sh office` to use the bigger map.

## Stopping

```bash
~/anzym_robot_ws/scripts/stop_navigation.sh
```

Every start script stops the previous session first, so you only need this to stop
entirely. Logs: `~/slam_logs/<mode>_<date>_<time>.log`.

## Robot dimensions (to verify)

Navigation checks collisions with the rectangle below, measured from the robot's reference
point `base_link`. The lidar position is defined relative to the same point. Both are set in
`anzym_rosorin/src/bringup/config/nav2_params_ackermann.yaml` (`footprint`) and
`src/bringup/launch/joystick_teleop.launch.py` (`base_to_lidar_tf`).

| Setting | Current value | Source |
|---|---|---|
| Body length × width | 0.276 × 0.210 m | measured M1, M2 2026-11-21 (model: 0.276 × 0.204) |
| Footprint (with 2 cm margin) | x −0.155…+0.161 m, y ±0.125 m → 0.316 × 0.25 m | measured body + 2 cm |
| `base_link` | model origin, about mid-body (body from 0.135 m behind to 0.141 m ahead); rear axle 0.085 m behind, front axle 0.092 m ahead | model, confirmed by M1/M4/M5 |
| Lidar position | **0.011 m** ahead of `base_link`, **0.164 m** up (`base_link` is at floor level) | ahead: HiWonder URDF, confirmed by M4; height: tape 2026-11-21 (URDF 0.136). Was 0.115 / 0.13 in our launch file (review R10) |
| Wheelbase | 0.177 m | firmware / HiWonder |
| Minimum turning radius (planner) | 0.30 m | from 45° steering, corrected by mapping data |

### Measure (tape, robot on the floor, wheels straight)

| # | Measure | Expected if the settings are right |
|---|---|---|
| M1 | Overall length, front-most to rear-most point (bumpers, wheels, anything) | ≈ 0.28 m — **measured 0.276 m** |
| M2 | Overall width, outside of left wheel to outside of right wheel | ≈ 0.20 m — **measured 0.210 m** |
| M3 | Front axle centre to rear axle centre | 0.177 m — **measured 0.177 m** |
| M4 | Lidar centre (middle of the spinning top) to the front-most point of the robot, measured level | 0.03 m (ours) or 0.13 m (HiWonder) — **measured 0.13 m (2026-11-21)** |
| M6 | Turning circle: full lock, slow full circle, diameter of the outside front wheel's track, left and right | — (sets `minimum_turning_radius`) |
| M5 | Rear axle centre to the rear-most point | — **measured 0.05 m (2026-11-21)** |

Send me M1–M5. From them I set the footprint around `base_link` and the lidar offset; M4
decides which lidar value is right.

### Check it on the robot (after any change)

Park the robot square to a flat wall or box, front bumper 0.20 m away by tape, then turn it
side-on at 0.20 m. In Foxglove (navigation layout) zoom in: the gap between the yellow
rectangle and the red wall dots should be 0.18 m (0.20 m minus the 2 cm margin) at the front
and at the side. A front gap that is about 10 cm off means the lidar offset is wrong.

## Depth camera (obstacles below the lidar)

The lidar sees one flat slice 0.164 m above the floor. The Aurora 930 depth camera adds what is
lower: `peripherals/depth_obstacle_filter` turns its cloud (~100k points, 9 Hz) into
`/depth_cam/obstacles` (points 4–40 cm above the floor, within 2.5 m, one per 5 cm cube, 5 Hz,
in `base_link`). The local costmap (3D voxel layer, 3 m window around the robot) and the
collision monitor use it; the global costmap stays lidar-only, because there camera specks
accumulated over a drive and crowded the planner. Readings nearer than 0.25 m and isolated
specks (< 3 samples per 5 cm cube) are dropped: on the glossy floor mat the camera sees almost
no floor and produced a ghost obstacle. If the topic stops, the collision monitor stops the robot.

**Seeing it in Foxglove:** GCS → Foxglove → *Camera layout* (Layouts → Import from file). Red
squares are lidar hits, cyan squares camera obstacles, the grid is 0.5 m. Works without navigation.
The navigation layout also shows the cyan points.

**Calibration (2026-11-21):**

| Step | How | Result |
|---|---|---|
| Camera height and tilt | `scripts/camera_floor_fit.py`, robot facing ~1.5 m of clear floor | 0.125 m up, 6.5° nose-down, roll 0.5° (ignored); floor residual 1.3 mm |
| Camera forward position | HiWonder URDF | 0.057 m ahead of `base_link` |
| Camera vs lidar | Box > 20 cm tall 1 m ahead, then 0.5 m left: cyan face must sit on the red line | not done yet |
| Depth scale | Box at a taped 1.00 m from the lens | not done yet |

Re-run the floor fit if the camera bracket is bumped or moved.

## Where am I? (self-localisation)

- **Remembered pose:** while navigating, the robot saves its position on the map whenever AMCL
  is sure of it (within 0.3 m and 20°), at most every 5 s and on Stop, in
  `maps/<map>.pose.json`. *Navigate* starts from there, so after a stop, restart, reboot or
  charge the scan should sit on the walls straight away. If the robot was carried elsewhere
  while off, correct it (below).
- **Find me** (GCS → Maps & missions, while navigating): spreads position guesses over the
  whole map. Then drive a few metres straight and one turn; the scan settles onto the walls.
  Look-alike corridors can fool it: check the robot arrow is in the right room.
- **Drift recovery:** AMCL now injects fresh guesses on its own when its scan match gets worse,
  so a slowly drifting estimate can re-converge without help.
- **By hand:** Foxglove *Publish pose estimate* still works and always wins.
