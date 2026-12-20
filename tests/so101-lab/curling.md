# Last Shot • offline sanity check

**Try varying stroke length at one speed.** In this simulation a free puck continued moving after it lost contact. Its final position depended strongly on the surface. At a 190 mm endpoint and μ = 0.25, raising the commanded speed from 0.40 to 0.55 m/s **shortened** the shot from 53 to 40 mm. The arm lags the target as it reverses.

Run `.venv/bin/python -B curling.py` here to regenerate `curling.csv` and print the comparisons. The script only uses local simulation assets.

## What was simulated

MuJoCo drives Hebbian’s soft-gripper-camera SO-101 position actuators through joint targets from `kinematics.py`. A rigid 60 × 44 × 3 mm, 3 g paddle pushes a free 32 × 14 mm, 5 g cylindrical puck on a level table without rails. The tool starts 120 mm from the shoulder axis, the puck at 180 mm. Target motion is 0.25 m/s out then 0.20 m/s back. All dimensions, friction and contact compliance are assumptions. The model omits cardboard flex, camera processing, RUA motion planning and real motor timing.

## Results in millimetres

At 0.5 ms simulation and command intervals, six resets per stroke produced nonoverlapping ranges **within each surface**. Landings are median centre positions from the nominal puck start. Coast is median travel after last contact for the 85 mm stroke. The errors are mean absolute distances to target on the second shot.

| Assumed μ | 65 mm stroke | 85 mm | 105 mm | Coast | Repeat error | Adjusted error |
|---|---:|---:|---:|---:|---:|---:|
| 0.12 | 42.6 | 65.6 | 91.2 | 36.2 | 17.99 | 3.25 |
| 0.25 | 23.4 | 46.5 | 72.0 | 17.6 | 1.55 | 1.31 |
| 0.40 | 17.2 | 40.1 | 64.5 | 11.4 | 7.68 | 2.22 |

Eight pairs per target (35, 55, 75 mm) per surface used initial stroke `85 + 0.8 × (target − 48)` from a rough middle-surface calibration. Add `0.8 × (target − observed landing)` once, clipping strokes to 60–110 mm. Each reset draws independent uniform placement errors of ±2 mm per axis and friction error ±0.01. Both second-shot alternatives share the same reset. The first reading has ±2 mm uniform error. Correction helped little on the calibration surface.

**Timing matters.** A 1 ms step preserved the ordering. Holding targets for 40 ms at that step still preserved it but increased the slick surface’s adjusted mean error to 6.8 mm. Minimum paddle clearance at the fixed speed fell from 3.0 to 0.3 mm. On the grippy surface, the middle stroke left only a median 2.9 mm gap between puck and the blade’s furthest reach. That may look like a push on video.

## First hardware test

Check paddle clearance through a slow unloaded sweep first. Use a marked start, a flat puck and a paper ruler in a fixed side view. Film five resets at each of two locally chosen stroke lengths. Look for a visible gap after release and separate landing bands. If they overlap, improve the reset or change surfaces before adding vision. Derive the correction gain from the two measured bands. The simulated targets are unsuitable as hardware commands.
