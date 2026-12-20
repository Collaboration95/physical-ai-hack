# Motion diagnosis: SO-101, 20 December

Source: 310 jobs in `.arm-local/pick/moves.jsonl`, the grasp frames, `tools/pick.py`, `tools/blk2.py` and the RUA profile. Nothing was moved for this analysis. The videos were not analysed.

## 1. What causes the thumping

- **Releasing held blocks in the air.** `stand()` opens the gripper wherever the arc lift ends. Rows 251–252 and 287–288 show a held block (jaw 0.28–0.29) released at tool z = 30 and 48 mm, so it falls 4–6 cm onto the wood.
- **Landing a finger on a block at full speed.** The descent is one 32 mm move at the 200°/s cap with today's doubled acceleration and jerk. Row 259 stopped at z = −4.5 for a −12 target, which is the block's top face, and RUA still reported `completed`.
- **Contact is invisible to the controller.** `settled_error_radians = 0.05` (2.9° per joint) accepts 5–12 mm of tool error. Only one move in the whole log returned `stopped_short` (the z = −32 probe, 9.3 mm short). Waiting for `stopped_short` detects nothing useful.
- **The surface guard does nothing.** It sits at −35 mm, 15 mm below the tabletop.
- **Not the cause:** IK orientation (tilt from vertical is 0.3–1.9° in every descent) and free-air descent accuracy (z error +0.6 mm). I found no table contact in the logged grasp descents.

## 2. Why it doesn't correct itself

- **Gravity sag is unmodelled.** After lateral or upward moves the tool sits low and short: servo steps average −4.3 mm in z and −3.4 mm in x, and lifts end 10–12 mm low. The servo "z = 20" is really 14–19 mm, so the fixed target pixel (385, 315) moves with parallax.
- **The descent undoes the sag.** The same commanded x, y shifts +1 to +5 mm in x on the way down (mean about 2 mm; 3.4 mm on the latest blue attempt). The doc's own margin is 10 px, about 2 mm, before the finger lands on the edge.
- **No look after z = 20.** The block and fingertip are both visible in the `-low` wrist frames, but nothing uses them.
- **The servo is slow, not coarse.** Commanded 3.1 mm steps produced 3.2 mm, so the arm can do fine moves. Each step costs about 0.7 s of process start and settle, and the fixed Jacobian closes only half the error per step (4–10 steps). Yaw stayed at 90° in almost every run, so `jac(yaw)` is unvalidated.
- **Slowing down alone doesn't help.** Row 305 used a 25°/s final approach and still missed (jaw 0.06): the error is lateral.
- The white "yellow" range also matches glare patches on the desk.

## 3. Sim versus real

Stand-up: 57% in sim, 1 of 5 on the arm. Stack: 18% in sim, 0 completed (rows 197–201 hit `pose_limited`). The sim assumes an isotropic 5 mm error. The real arm has a systematic 2–5 mm x shift, 4–10 mm z sag, soft fingers and neighbours 10 mm apart. Two of four arc lifts ran into the reach limit at x ≈ 261–284.

## 4. Fixes, in priority order

1. **Lower before release** (`blk2.stand`). If the jaw still reads above 0.2 after the arc, descend to the contact height first, then open. Never open above z = 0 with a held block.
2. **Guarded descent** (`pick.py`, new `Arm.down`). Go fast to z = +2, then 4 mm steps with `speed=30`, `secs=0.4`. After each step compare achieved z with the commanded z from the job record. Stop when the gap exceeds 2.5 mm and back off 2 mm. Have `job()` return each step's achieved pose.
3. **Use achieved poses, and finish every servo step downward.** In `servo()`, command `[pose(x, y, ZS+6), pose(x, y, ZS)]` as one job. Read the x, y, z from the record, not the request.
4. **Re-servo at z = +2.** Measure a second target pixel there once, on a good grasp. Use `tol=4`, at most 3 steps, then descend the last 14 mm.
5. **Pre-compensate the descent shift.** Until fix 4 works, subtract the measured shift (about 2 mm in x) before descending. Log it per attempt.
6. **Gentle limits near the table.** Add `acc` and `jerk` arguments to `pose()`. Below z = 25 use speed 60°/s, acceleration 150°/s² and jerk 2300°/s³. Keep the fast profile for transit.
7. **Arc toward the base when far out.** In `stand()`, use `dx = -ARC` when `hypot(x + ARC, y) > 255`.
8. **Online Jacobian (Broyden).** After each step: `J += outer(de - J @ dx, dx) / (dx @ dx)`, with the achieved `dx`. This fixes the half-gain and any yaw error.

Later: one `rua job run --interactive` process that streams poses, to remove the 0.7 s per step. Leave `force_fraction` at 0.1: held blocks read a stable 0.28–0.29 through the lift.
