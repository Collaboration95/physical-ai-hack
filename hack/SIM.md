# SIMULATION: Hebbian RUA MuJoCo SO-101 (not the real arm)

Everything here is **simulation**. The real arm uses `.arm-local/` on API 8792 and is not touched.

- Sim API: `http://127.0.0.1:8892` (media 8881). Real arm: 8792.
- Model: `so101-soft-gripper-camera-assembly` (same as real), profile `jibnip-sim`, MuJoCo physics.
- Files (all gitignored): `.sim-local/` (store/controllers/main.json, sim.toml, environment.xml, run_sim.py, venv, logs).

## Start (detached)
    ./.sim-local/start.sh
Starts the sim server, then MuJoCo, both with nohup. Logs: `.sim-local/server.log`, `.sim-local/mujoco.log`. Ready in about 10 s.

## Stop
    ./.sim-local/stop.sh

## Use (always set the API URL and a separate connection name, so the real-arm connection is not shared)
    export RUA_API_URL=http://127.0.0.1:8892 RUA_CONNECTION=sim
    .venv/bin/rua state ; .venv/bin/rua describe
    .venv/bin/rua connect --no-record
    .venv/bin/rua enable arm
    echo '{"steps":[{"arms":{"arm":{"goal":{"position_mm":[220,0,60],"orientation":{"approach":[0,0,-1],"jaw_yaw_degrees":85}},"max_joint_speed_degrees_per_second":40,"gripper_opening":1.0}}}]}' | .venv/bin/rua job run - --purpose "sim hover"
    .venv/bin/rua disable arm ; .venv/bin/rua disconnect
    .venv/bin/rua camera snapshot sim_overview --out .sim-local/overview.jpg   # also sim_wrist

## Scene
- Plain floor at z=0 (no table). Arm base is at z=0 on the floor.
- One block, 75x25x15 mm, centre x=220 mm, y=0, lying flat (orange; top at z=15 mm), free body, mass 30 g.
- The real table is 35 mm below the real base (`surface_guard -0.035`); the sim surface is at base height, so z values differ from real by 35 mm.

## Calibration
Not applied. Feetech joint offsets/signs and gripper offset map motor ticks to joint angles on hardware; the sim reports joint angles directly, so they have no meaning there. The real gripper endpoints (-0.162 / 2.099 rad) and the lowered surface_guard and speed settings are also not copied; the sim uses profile defaults.

## Test result (simulation, 20 Dec)
- Hover x=220, y=0, z=60, approach straight down, yaw 85, 40 deg/s: completed, position error 2.8 mm, orientation error 0.8 deg.
- Yaw 0 is not reachable (solver suggests 20.8). Yaw 20.8 and yaw 0 at the default 143 deg/s tripped the effort limit on wrist_roll (needs a ~70 deg roll). The sim's rest wrist_roll is about -88 deg, so keep the yaw near 85 or slow down.
- Everything is simulated; no physical motion.
