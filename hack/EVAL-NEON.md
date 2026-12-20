# Blunt Review: Why SO-101 Manipulation Is Failing

**Verdict:** ~70% method/setup, ~30% hardware. You are running an uncalibrated, open-loop pick pipeline on a 5-DOF hobby arm outside its accurate workspace.

## 1. Root Causes (Ranked)

1. **Uncalibrated visual servoing & blind descent (Method — #1 killer).**
   `tools/servo.py` and `tools/blk2.py` servo at `z=20–30 mm` using a fixed Jacobian `J` and trial pixel `T=(385,315)`, then drop blind to `z=-12`. Because the wrist camera sits offset and angled behind the fixed jaw (`yel2-up-iphone.jpg`), depth error adds millimeter parallax. Worse, `blk2.py` masks `y≥420` while blocks extend off-frame (`blu-s11-wrist.jpg`, `blu-low-wrist.jpg`), so `cen[i]` tracks a *clipped-blob* centroid, not the block center or end; `servo()` often hits its 12-step cap unconverged; and `stand()` arcs in world `+x` (`x + dx`) ignoring yaw. Fixed-jaw edge crashes follow (`grn-low-wrist.jpg`; `moves.jsonl` row 260 stalled at `z=-4.5`).
2. **Servo droop, compliance, and reach limits (Hardware).**
   `docs/arm.md` cites ~3 mm error, but 253 `move_to_pose` records in `.arm-local/pick/moves.jsonl` show **6.4 mm median / 10.7 mm p90 / 14.9 mm max** 3D error, **−4.5 mm median Z droop**, and 1.4°–2.5° joint error. Error is **2.5 mm** (median) at `r<200 mm`, jumping to **6.6–11.3 mm (p90)** at `r=250–300 mm`, with **7 `at_joint_limit` failures** (both `arc lift` runs, rows 272 & 308; stacking, rows 198–202).
3. **Asymmetric gripper + hostile scene (Hardware + Setup).**
   SO-101's 1-moving-jaw claw leaves ~5 mm clearance: minor error makes the fixed jaw bump targets (`sw1-low-wrist.jpg`) or clamp the metal clasp (`die4-closed-wrist.jpg`), while soft tips hide small grasps (`grip=0.004`). Touching blocks, blown-out yellow exposure, and the dangling wrist USB cable (`yel2-up-iphone.jpg`) compound every miss.

## 2. Better Arm or Gripper?

- **UR5 / Franka alone:** Eliminates droop and joint limits (~**+25–30 pp** on simple picks, still <65%), but won't fix uncalibrated parallax, clipped-centroid servoing, blind descent, or the world-`+x` arc bug.
- **Parallel 2-finger gripper on SO-101:** Higher ROI (~**+25–35 pp** on isolated picks)—symmetric jaws self-center ±6 mm XY error instead of crashing a fixed finger into targets.

## 3. What Successful SO-101 Teams Do Differently

- **Teleop + visuomotor policies (LeRobot + ACT / Diffusion / SmolVLA):** 30–50 joint-space demos at 20–30 Hz bypass IK, calibration, Jacobians, and droop, correcting continuously through contact.
- **Working classical pipelines:** Fixed overhead camera with **ArUco tabletop homography**, locked exposure, targets in `r=150–220 mm`, and wider-tolerance objects.

## 4. Next 2 Hours: Fix One Pick or Pivot?

**Honest call: drop stacking (18% in sim) and stand-up. Pivot to pushing / paddle-aligning / domino-triggering** (MuJoCo: 99–100% at 15 mm error—matches your 6–11 mm hardware reality).

If you insist on **one >80% pick** (isolated bare die or single block):
1. **Shrink & clean workspace:** Keep target in `r=170–210 mm`, isolate it, tie the USB cable up the arm, lock exposure.
2. **Servo deeper + retry:** Re-servo at `z=0` on a non-clipped feature, compensate Z droop, auto-retry on `grip`/post-lift check.
3. **Add grasp margin:** Remove keychain metal clutter and add thin high-friction jaw pads.
