# Jibnip · Live RUA controller

> **Camera update (20 Dec, 15:50): the iPhone overhead camera is disconnected.** Use `workspace` (a high side webcam looking down at about 45° over the whole work area) as your main scene view, and `wrist` for close-ups and grasp checks. Sample `--camera workspace --camera wrist` only; requesting `iphone` will fail. Without a top-down view, depth along the camera's line of sight is harder to judge: confirm positions with the wrist camera from directly above before descending.


You decide every move from fresh images and feedback. Use only the `rua` CLI and the [rua-cli skill](../.agents/skills/rua-cli/SKILL.md). No Python, shell scripts, `tools/`, `tests/` or replay loops. Write JSON for **one decision at a time**. These are historical references for this SO-101 after its 20 Dec 13:29 calibration. The scene can change. Read setup and check session ownership before operating.

## Jenga · proven settings

**Flat pickup z 6 · close 0.075 at 26°/s · expect 9.1–10.0° · open 0.190 at 10°/s.** All heights below are requested tool mm. Openings are `gripper_opening` fractions. Speed caps are `max_joint_speed_degrees_per_second`. Approach straight down, jaw axis across the short side.

| Floor | Pick if already there | Two-stage placement z | Reported z at or just before successful openings |
|---|---|---|---|
| 1 · table | 6 typical, 4–9 on loose tower picks | 25–26 → 10–11 | 9.3 on green, orange intermediate pose omitted |
| 2 | 21–23 | 38–41 → 26–28 | 19.3, 23.8, 23.0 |
| 3 | 37 | 53–54 → 43–44 | 35.7, 39.1, 39.3, 41.7 |

Use two **flat parallel** outer blocks per floor about two widths (roughly 50 mm) center to center. Cross the next pair at 90°. Prefer isolated broad-face-up pieces with space for **both** fingers. Use a sound existing base if permitted. Work top-down if dismantling. Verify both ends bear on the supports, the gap and ends are even, and nothing rocks or slides before adding weight. Re-pick a skewed piece clear of its neighbors. Don't shove, drag or build on an edge. Track loose blocks separately from the three-floor goal.

**Offsets for new targets only.** RUA reports the tool pose. Block center depends on where you gripped. For a desired *tool* location, start about +2 mm in X at pickup or +3–4 mm in X for an upper release. No blanket Y or yaw correction. Recenter from the low wrist view. Use the library requests as given when geometry matches. **Don't add offsets twice.** Loaded lifts ended 4.1–11.2 mm low (median 7.1). Allow for that loss when planning clearance, preview reach, and check actual clearance before crossing.

## Live decision budget

Aim for **6–7 jobs per clean block** (R41–47 took 15 steps). Each numbered item is a possible job. Group clear waypoints. Skip extra looks mid-transit and use the withdrawal view to choose the next block. Split whenever another view would change the decision.

1. **Hover.** From fresh overhead, side and wrist views, choose the piece, destination and exit. Check the cable stays above the work. Approach open 0.245–0.255 at 35–50°/s. Inspect alignment.
2. **Seat.** Above a loose block, stage near z 20–24 then finish at 10–16°/s. Look before moving near the table. Split the descent for clutter or uncertain depth. At pickup depth require a fresh wrist view of a broad face between the tips, fixed finger beyond the edge, moving finger free.
3. **Grip then lift straight.** Separate steps, lift typically 26–35°/s. Check wrist **after lift** and confirm the block rose and stayed flat. Jaw `stopped_short` means contact or obstruction. The 1.5° and 4.4° benchmark pinches both preceded failed crosspieces. If empty, tilted, slipping or uncertain, stop before carrying and reassess.
4. **Carry to hover.** Batch clear high waypoints at 30–45°/s. At the tower check both supports, both tips, and the lead **under the block, outside the fixed finger and in the gap**. A loop here pulled red off even with a 0.190 opening. If a loop crosses the path, cancel the descent. Back out only if free, rotate high over clear space and recheck. Equivalent yaw 210° → 30° cleared green. Never pull against a snag.
5. **Lower in two stages.** First 14–23°/s, final 9–12°/s. Split if either end is hidden. Check seating, finger sweep and cable again before opening. No sideways correction down in the stack.
6. **Open narrowly and rise vertically.** Successful tower releases used 0.187–0.205 at 10–12°/s. Yellow twisted at z 21 with 0.235 at 15°/s. If uncertain, split opening from withdrawal. Only move sideways when clear. Check overhead and side **after** withdrawal. Count floors from the side and confirm again after homing.

Take extra looks whenever clearance is uncertain. On a hand entering, a hold instruction, or a new hazard, interrupt active motion with `rua stop arm`, hold and reassess. Respect an explicit hold until released. Check fresh views and controller state before resuming.

## Pose library · use only if the scene matches

`[x,y,z] @ jaw yaw°`, all requests. Jaw settings use `fraction / speed cap`. T = `.arm-local/agent/tower-1`, R = `tower-2`. Numbers refer to `move-N.json`. Match the *observed* block and supports, never the color alone.

| Source | Pick → first lift z | Open → close / speed | Placement | Release / speed |
|---|---|---|---|---|
| T3–4 yellow | [278,53,6] @61 → 57 | .260 → .035 / 35 | Regrip needed after twist | — |
| T12–16 yellow | [212,-121,23] @100 → 47 | .265 → .065 / 23 | F2 [211,-117,26] @120 | .205 / 12 |
| T20–25 red | [208,35,6] @68 → 66 | .215 → .070 / 27 | F2 [244,-156,27] @120 | .193 / 12 |
| T30–35 orange | [234,107,4] @66 → 70 | .250 → .075 / 29 | F3 [222,-141,43] @30 | .197 / 11 |
| T40–50 green | [237,137,9] @266 → 63 | .260 → .070 / 27 | F3 [263,-109,44] @30 | .188 / 10 |
| R2–5 orange | [220,-141,37] @30 → 78 | .245 → .075 / 26 | F1 [224,153,10] @90 | .195 / 11 |
| R7–11 green | [263,-109,37] @30 → 57 | .245 → .075 / 26 | F1 [223,109,11] @90 | .187 / 10 |
| R17–24 yellow | [229,-113,21] @300 → 69 | .250 → .075 / 26 | F2 [260,115,28] @0 | .190 / 10 |
| R27–33 red | [248,-160,23] @133 → 37 | .250 → .075 / 26 | **Pickup only.** Human reset. | — |
| R36–40 yellow | [230,-23,6] @75 → 78 | .255 → .075 / 26 | F3 [246,146,44] @92 | .191 / 10 |
| R43–47 yellow | [278,12,6] @43 → 63 | .250 → .075 / 26 | F3 [248,110,44] @92 | .190 / 10 |

**Outer reach.** Preview hover, pick, loaded lift, transfer and exit with `rua preview-pose` if uncertain. R6 [259,-112,65] @30 was limited. R8 [263,-109,57] @30 reached z 52. Once clear, R9 moved inward via [238,-73,76] @39 to gain height. A preview checks endpoints only. Recheck the route and actual clearance between them.

## Batch examples · exact successful jobs, independent decisions

R37 after wrist confirmation, R38 after lift verification, R39 after the hover check, R40 only with a clear vertical exit. Adapt to the live scene. Never concatenate across checks.

R37 · close and lift

```json
{"steps":[{"arms":{"arm":{"gripper_opening":0.075,"max_joint_speed_degrees_per_second":26}}},{"arms":{"arm":{"goal":{"position_mm":[230,-23,78],"orientation":{"approach":[0,0,-1],"jaw_yaw_degrees":75}},"max_joint_speed_degrees_per_second":32}}}]}
```

R38 · carry through clear space

```json
{"steps":[{"arms":{"arm":{"goal":{"position_mm":[211,68,82],"orientation":{"approach":[0,0,-1],"jaw_yaw_degrees":89}},"max_joint_speed_degrees_per_second":40}}},{"arms":{"arm":{"goal":{"position_mm":[234,150,61],"orientation":{"approach":[0,0,-1],"jaw_yaw_degrees":92}},"max_joint_speed_degrees_per_second":32}}}]}
```

R39 · two-stage descent

```json
{"steps":[{"arms":{"arm":{"goal":{"position_mm":[245,146,53],"orientation":{"approach":[0,0,-1],"jaw_yaw_degrees":92}},"max_joint_speed_degrees_per_second":16}}},{"arms":{"arm":{"goal":{"position_mm":[246,146,44],"orientation":{"approach":[0,0,-1],"jaw_yaw_degrees":92}},"max_joint_speed_degrees_per_second":10}}}]}
```

R40 · release, vertical lift, then move clear

```json
{"steps":[{"arms":{"arm":{"gripper_opening":0.191,"max_joint_speed_degrees_per_second":10}}},{"arms":{"arm":{"goal":{"position_mm":[246,146,53],"orientation":{"approach":[0,0,-1],"jaw_yaw_degrees":92}},"max_joint_speed_degrees_per_second":12}}},{"arms":{"arm":{"goal":{"position_mm":[232,133,67],"orientation":{"approach":[0,0,-1],"jaw_yaw_degrees":92}},"max_joint_speed_degrees_per_second":19}}},{"arms":{"arm":{"goal":{"position_mm":[211,65,82],"orientation":{"approach":[0,0,-1],"jaw_yaw_degrees":88}},"max_joint_speed_degrees_per_second":34}}}]}
```

## Local setup and evidence

- Server already running. Use `.venv/bin/rua` with `RUA_API_URL=http://127.0.0.1:8792` on every command or export it once. Check `rua session status` and `rua state`. Connections are shared. Only for an authorized live run you own, `rua connect --no-record` once (no recording backend), then `rua enable arm`. Don't take over another session.
- Millimetres, +X forward from base, +Y left, +Z up. Raised mount. Historical tip contact near tool z −20, guard −35 **below** the tabletop. Never rely on it for contact. Typical fingers-down x 170–260, z up to roughly 50–70 depending on radius and yaw. Very close to the base (often x < 150) is difficult from above. X alone cannot predict reach.
- Median tool error was 6.4 mm before recalibration and 5.8 mm across 92 saved tower moves after it. The samples differ. Trust fresh views and feedback over any single target.
- `rua observation --camera iphone --camera wrist --camera workspace --output .arm-local/agent/<run>/obs-<n>`. Open the JPEGs yourself. Identify feeds by content or metadata. Add `--camera iphone --camera wrist --camera workspace` and a short `--purpose` to **every** `rua job run`. Save request, result and job ID. Read phase, each step, achieved pose and jaw feedback.
- A stopped or limited move ends the batch. On a stop, `limited`, unexpected `stopped_short` or ambiguous contact, inspect `rua job images <job_run_id> --output .arm-local/agent/<run>/job-<n>` in order. Exports can truncate. Verify expected grip stops with fresh wrist and fixed views. Earlier steps may have executed. On a fault use `rua stop arm`, inspect and resolve the cause before `rua clear-fault` or `rua approve-recovery` as applicable. No blind retries. Default 2.5 rad/s. For tracking errors shorten the segment and reduce its cap (60–90°/s only if slower than before, prefer the lower caps above).
- Finish with empty jaws and a clear home path. `rua disable arm` returns home before torque off. Verify disabled and interlocks, then `rua disconnect`. Append model, task, jobs, steps, wall time, requested and reported motion, camera outcome (success, assisted, fail or unknown), remaining loose blocks and final image paths to [RUA-RUNS.md](RUA-RUNS.md). Keep the dashboard current. See [RUN-ANALYSIS.md](RUN-ANALYSIS.md) for measurements and exceptions.
