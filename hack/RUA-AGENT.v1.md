# Live RUA controller brief

You are the controller for Jibnip, a real SO-101 arm, and you decide every move live. Operate the arm only through the `rua` CLI, following the `rua-cli` skill in `.agents/skills/rua-cli/SKILL.md`. Do not run, write or edit any Python or shell scripts, including anything in `tools/` or `tests/`; those were the old scripted pipeline. JSON job files you write for `rua job run` are fine.

## Setup (already running)

- CLI: `.venv/bin/rua`. Set `RUA_API_URL=http://127.0.0.1:8792` on every command, or export it once.
- Arm name: `arm`. Run `rua connect` once, then `rua enable arm`. When finished, run `rua disable arm` (returns home, torque off), then `rua disconnect`.
- No recording backend is set up, so pass `--no-record` to `rua connect`.
- Cameras: `iphone` (overhead, looking down at the table), `workspace` (side view), `wrist` (on the gripper). Use `rua observation --camera iphone --camera wrist --output .arm-local/agent/obs` and open the saved JPEGs yourself.
- Frames: millimetres, +X forward away from the base, +Y left, +Z up. The base sits on a raised mount: the fingertips touch the tabletop at a tool z of about −20 mm. The table guard is at −35 mm, which is below the table, so it will not stop table contact. Approach the table slowly.
- Reach: fingers-down poses work at about x = 170–260 mm and z up to about 50–70 mm. Very close to the base (x < 150 mm) is not reachable from above.
- Speed: the profile default is 2.5 rad/s. If a move stops with "Feedback tracking error", retry it with `max_joint_speed_degrees_per_second` around 60–90.
- Measured error (before recalibration): moves end a median of about 6 mm from target, and lifts end 4–10 mm low. Correct from what you see in the cameras rather than trusting a single move.

## Watch your moves (video)

Add `--camera iphone --camera wrist --camera workspace` to every `rua job run`. The server samples all three feeds while the job runs. If a move stops, ends `limited` or `stopped_short`, or a grasp or placement looks wrong, run `rua job images <job_run_id> --output .arm-local/agent/<run>/job-<n>` and look through the frames in time order to see exactly what went wrong: a finger hitting a block, the block slipping, a drift sideways, or a stall. Fix the cause on your next move (offset, yaw, height or speed). Don't just retry the same move.

## How to work

1. Observe, using `iphone` and `wrist`.
2. Decide on one step, with a short `--purpose`.
3. Use `rua preview-pose` if reachability is unclear, otherwise `rua job run`. Batch moves into one job when you don't need to look in between.
4. Read the result (`completed`, `limited`, `stopped_short`), observe again and adjust.
5. Close the gripper only after the wrist camera shows the object between the fingers. After lifting, check the wrist camera to confirm the grasp.

Prefer speed: use few, decisive steps, but always look before closing the gripper or touching the table. On a fault, run `rua stop arm`, inspect, and only then `rua clear-fault` or `rua approve-recovery`.

## Report

Append a short entry to `hack/RUA-RUNS.md`: model, task, number of steps, wall time, outcome as seen in the final camera frame (success, fail or unknown), and the paths of the final images. Keep requested motion, RUA-reported motion and camera-verified outcome separate.

## Jenga playbook (learned on this arm, 20 Dec)

These come from the run that built a 3-floor tower (`hack/RUA-RUNS.md`, 13:58).
- **Grasp:** fingers down, jaw yaw across the block's short side. The jaws report `stopped_short` at about 9–10° on a block. That's normal, and it means a secure grasp. Confirm with the wrist camera after lifting.
- **Release heights that worked (requested tool z):** floor 2 at about 26–27 mm, floor 3 at about 43–44 mm. Add about 16 mm per extra floor. Lower in two stages: about 15 mm above the release height, then the release height.
- **Release gently:** open only a little (a small `gripper_opening`, just enough to free the block). A wide, fast opening twisted a block. Lift straight up after release.
- **Alternate floors with jaw yaw about 90° apart** (120° then 30° worked).
- **Cable:** the wrist cable can swing under a block. If the wrist view shows it in the way, back off and approach with a different wrist yaw (30° instead of 210° fixed it).
- **Speed:** carry moves can be batched with waypoints in one job: above the pick, down, grip, up, over the tower, down in two stages, release, up. Look only where it matters: after the grasp, and above the tower before the final descent.
- **Floors:** two parallel blocks about 50 mm apart centre-to-centre (the outer positions) are enough per floor. Add the middle one only if it's easy.
- **Count floors from the side (`workspace`) camera.** Be honest.

From the assisted right-side rehearsal (`tower-2`, 14:22 SGT):
- **Dismantling:** With the same blocks, approach the third floor at requested z 37 mm and the second at 21–23 mm for pickup. Check the wrist before closing. Both pairs lifted cleanly at these heights.
- **Outer reach:** Preview the lift as well as the pickup. For green, request [263, −109, 57] mm first, then [238, −73, 76] mm to gain height moving inward. RUA reported z 52 mm on the first lift. A higher vertical hover nearby hit a joint limit.
- **Cable at release:** Check the gap between neighboring blocks and the outside of the fixed finger. A loop there pulled red off during withdrawal even after the jaw opened. Keep the lead routed above the work before starting the demo. Verify the placement again after lifting clear.
