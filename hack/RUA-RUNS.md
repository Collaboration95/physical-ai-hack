# RUA runs

## 2026-12-20 13:32 SGT · GPT-6.3 Astra · Success

Moved the isolated light-blue block from outside the left edge into the black rectangle. 10 RUA jobs, 11 steps, one grasp, 97 seconds from connection to final observation.

- Requested pickup at [249, −190, 10] mm, lift to z 36 mm and release at [221, −117, 6] mm.
- RUA reported [242.8, −188.8, 1.6] mm at approach, z 27.4 mm after lift and [217.2, −117.1, 4.9] mm at release. The jaw stopped at 9.7° against a 1.7° target. All jobs completed. Disconnect occurred during the last second of homing. Disable completed and subsequent feedback confirmed disabled with no interlocks.
- The wrist view confirmed the block stayed in the jaws during the lift. The final overhead view shows it flat inside the outline immediately left of green.
- Final overhead `.arm-local/agent/astra-13/000.jpg`, side `.arm-local/agent/astra-13/001.jpg`, wrist `.arm-local/agent/astra-13/002.jpg`.

## 2026-12-20 13:36 SGT · GPT-6.3 Astra (Hebbian reference agent, OpenAI API, medium reasoning, fast inference) · Success

Ran `pnpm --filter @hebbian/agent start --provider openai --model gpt-6.3-astra --reasoning-effort medium --inference-mode fast --camera iphone,wrist`. Moved the isolated yellow block from outside the top-right of the rectangle to inside it. 94 s wall time, 11 model calls, 10 `run_job` calls (6 completed, 4 stopped). The agent re-planned after each stop. 133,850 input tokens (100,771 cached) and 1,150 output tokens.

- The 4 stopped moves were tracking-error stops on shoulder_lift: error 0.247 rad against a 0.246 rad allowance on a 3.5 rad/s move. This is likely due to our speed override in `.arm-local/so101.toml` (profile default 2.5 rad/s). The agent slowed down and continued.
- The model reported success. A fresh overhead frame taken by Claude afterwards confirms the yellow block is flat inside the outline, with the other blocks unmoved: `.arm-local/agent/native-astra-1-verify/000.jpg`. Full log: `.arm-local/agent/native-astra-1.log`.
- Afterwards the arm was disabled (home, torque off) and the session disconnected.

## 2026-12-20 · GPT-6.1 Terra (low reasoning, priority tier) · Fail

Task: move an isolated colored block from outside the outline into it. 0 RUA jobs, 0 job steps, approximately 34 seconds from connection to disconnect. The final overhead image shows no block was moved inside during this run.

- Requested motion: none; the remaining outside colored blocks appeared clustered near other blocks or beyond practical reach, based on the overhead view and earlier run coordinates. Their exact positions were not measured.
- RUA-reported motion: enable and disable completed; final observation reported the arm disabled with no interlocks. No grasp or placement was attempted.
- Final overhead `.arm-local/agent/terra-2/000.jpg`; wrist `.arm-local/agent/terra-2/001.jpg`. Session disconnected.

## 2026-12-20 · GPT-6.3 Astra via Codex (medium reasoning, priority tier) · Success

Jenga bridge on the real arm. 10 completed jobs, 12 steps, one grasp, 101.5 seconds from connect to disconnect. Final overhead and side views show yellow resting crosswise on green and the light-blue block to its right. The row stayed in place.

- Requested pickup [179, 2, 3] mm at yaw 194°, lift to z 55 mm and placement [251, −64, 21] mm at yaw 158°. RUA reported pickup z 2.0, lift z 49.5 and release [244.9, −60.2, 17.1] mm. The actual gap was not measured.
- All jobs requested three cameras. Job 5 reported jaw contact as stopped_short at 9.7°. The truncated export contained eight overhead frames showing yellow rising with the fingers. The separate wrist view confirmed a stable grasp, so I kept the grip. I shifted the hover toward green and lowered in two stages before opening slowly. No failed moves. Disable completed with no interlocks and the session disconnected.
- Final images under `.arm-local/agent/astra-jenga-1/final/` are `000.jpg` (overhead), `001.jpg` (side) and `002.jpg` (wrist).

## 2026-12-20 · GPT-6.3 Astra (Hebbian reference agent, medium reasoning, fast inference) · Jenga layer, second block · Success with a flaw

`--inference-mode ultrafast` is rejected for gpt-6.3-astra; it is supported only on gpt-6.2-astra, gpt-6.2-sol, gpt-6-astra and gpt-6.1-sol. It refused before any motion. This run used fast instead, with all three cameras. It placed the isolated light-blue block parallel to the yellow crosspiece, across the green and light-blue supports. 135 s wall time, 17 model calls, 14 `run_job` calls with no tracking-error stops (default speed), 313,201 input tokens (259,164 cached) and 1,955 output tokens.

- During release the yellow crosspiece tipped onto its narrow side. The agent saw this in the overhead view, made 4 corrective nudges and straightened it, but it stayed on its edge.
- A fresh overhead and side frame taken by Claude confirms a two-block layer on the supports: `.arm-local/agent/native-jenga-verify/000.jpg`, `001.jpg`. Log: `.arm-local/agent/native-astra-jenga-fast.log`.

## 2026-12-20 13:58 SGT · GPT-6.3 Astra via Codex (high reasoning, priority tier) · Three-floor tower · Success

Jibnip completed 52 RUA jobs and 72 steps in 519.23 seconds from connection to disconnect. The final side and overhead views show three standing floors after homing. I used the existing flat light-blue, green and light-blue row at the left edge of the rectangle. I placed four distinct blocks in five grasps, first yellow and red across the base, then orange and green across those two. The top pair has a slight overhang.

- Requested final release tool z for yellow, red, orange and green was 26, 27, 43 and 44 mm at jaw yaws of 120°, 120°, 30° and 30°. RUA reported 23.8, 19.3, 35.7 and 39.1 mm at opening. These are tool readings. Block clearances and angles were not directly measured.
- Job 8 reached z 16.8 mm on the first yellow release. Wrist frames show yellow turning as the jaw opened, and the green support shifted. I lifted yellow again, squared it above the base and released higher with a smaller opening in job 16. Job 44 showed the wrist cable crossing under green on approach. I backed away, turned the wrist over clear table space and approached at 30° instead of 210°. Nothing fell.
- All jobs requested all three cameras. The five jaw closures reported `stopped_short` at 9.1–10.0° on contact. I reviewed the available frames in order and confirmed each lift separately by wrist camera. Exports were truncated to eight frames each, some overhead only. No job failed or hit a tracking stop. Disable completed, feedback showed disabled with no interlocks, and the session ended.
- Final overhead `.arm-local/agent/tower-1/final/000.jpg`, side `.arm-local/agent/tower-1/final/001.jpg`, wrist `.arm-local/agent/tower-1/final/002.jpg`. Requests, results, observations and reviewed frame exports are under `.arm-local/agent/tower-1/`.

## 2026-12-20 · Benchmark: GPT-6.3 Astra reasoning low vs medium (Hebbian reference agent, OpenAI API, fast inference, 3 cameras)

Four Jenga steps in the right half of the rectangle, alternating effort. Outcomes were checked by Claude in the after-images in `.arm-local/agent/bench/`. The cost is an estimate at standard list prices ($8 input, $0.40 cached, $40 output per million tokens); the fast-inference surcharge is not included.

| Step | Effort | Wall | Jobs (stopped) | Model calls | Est. cost | Camera-verified outcome |
|---|---|---|---|---|---|---|
| 1. Lay one block | low | 66 s | 7 (1) | 8 | $0.27 | ✅ placed |
| 2. Parallel block, 50 mm apart | medium | 76 s | 8 (0) | 9 | $0.32 | ⚠️ parallel but nearly touching, not 50 mm (model claimed 50 mm) |
| 3. Crosspiece over both | low | 94 s | 11 (1) | 12 | $0.41 | ❌ on its narrow edge, support shifted (model reported fail) |
| 4. Second crosspiece | medium | 196 s | 21 (1) | 25 | $0.97 | ❌ knocked the stack apart, then stopped because the wrist cable was draped in the work area (model reported fail) |

The 3-floor tower was untouched throughout. Compare GPT-6.3 Astra via Codex at high effort, which built 3 floors (4 blocks placed) in 8 min 39 s with no failed job.

## 2026-12-20 14:22–14:30 SGT · GPT-6.3 Astra via Codex (high reasoning, priority tier) · Three-floor rehearsal · Assisted success

The final side and overhead cameras show one standing six-block tower on the right after homing. Orange and green form the base, red and yellow span them, and two parallel yellows form the top. The top pair is slightly offset. Five colored blocks remain loose, including the old base row on the left. I stopped at the three-floor target.

- Jibnip lifted six distinct blocks in six grasps, taking the old stack apart from the top down and adding two loose yellows. Five placements held unaided. Red came off the second floor during withdrawal in job 33 with the cable between the crosspieces. It was back in place at the start of job 34 without a robot re-placement. The user rerouted the cable. Hands were visible during job 34, which was already running when the hold instruction arrived. I held still after that job and checked the cameras until the work area was clear before resuming.
- 478.25 s from connection to disconnect, including the pause. All 47 jobs requested three cameras. RUA recorded 108 steps, 46 completed jobs and one limited hover in job 6, with no tracking faults. I used a shorter vertical lift at the edge and gained height moving inward. All six jaws-on-block stops were 9.1–9.9°. I reviewed the available truncated frame exports and verified each lift by wrist camera.
- Requested top placements were [246, 146, 44] and [248, 110, 44] mm at 92° yaw. RUA reported [241.7, 147.3, 39.3] and [246.8, 106.6, 41.7] mm immediately before opening. These are tool positions. The cameras establish the floor count. Disable completed with no interlocks and the client disconnected.
- Final overhead `.arm-local/agent/tower-2/final/000.jpg`, side `.arm-local/agent/tower-2/final/001.jpg`, wrist `.arm-local/agent/tower-2/final/002.jpg`. The parked gripper partly overlaps the side view. See `obs-47/001.jpg` for the tower before homing and `job-33/` and `job-34/` for the cable sequence under `.arm-local/agent/tower-2/`.

## 2026-12-20 · Offline review through 14:30 SGT

[Attempt ledger and failure catalogue](RUN-ANALYSIS.md) · [Updated live brief](RUA-AGENT.md). No new motion. Three clarifications from the saved evidence follow.

- The 13:36 native log shows two tracking trips (shoulder lift and wrist roll) and two joint limits. The fast Jenga log also records a joint-limited exit in job 9.
- [Benchmark 2 overhead](../.arm-local/agent/bench/after2/000.jpg) shows a gap of roughly one block width. Exact center spacing in millimetres remains unverified.
- [Rehearsal frame 00385](../.arm-local/timelapse/tower-2/iphone/00385.jpg) confirms the manual red reset between jobs 33 and 34. Across both towers, 11 lifts were visible and 9 of 11 placements held in alignment without assistance.

## 2026-12-20 · 14:42 SGT · Final take and centered green cap

**GPT-6.3 Astra via Codex (high reasoning, priority tier, analysis-based brief v2)** · Real SO-101 Jibnip · `.arm-local/agent/final-1/`

Starting with 11 scattered colored blocks, Jibnip built one central tower. The overhead and side views after withdrawal show **five floors, ten blocks**. From the table up the pairs are yellow/red, blue/red, blue/green, yellow/orange and blue/yellow. Success with setup assistance. All ten tower placements were by the arm and held after withdrawal. The user fixed the cable loop. Loose blocks changed position outside the jobs, including yellow between job 62 and the parked view and three pieces between job 86 and the start of job 87. One loose green remained at the five-floor check.

- Jobs 1–62 built three floors in six grasps. [Clear overhead](../.arm-local/agent/final-1/obs-62/000.jpg) and [side](../.arm-local/agent/final-1/obs-62/001.jpg). The arm backed away from crowded pickups and used a shorter lift near the reach limit. A low cable loop at job 36 prompted a high retreat and another approach before placing red. All 62 jobs and 120 steps completed. The first session ran 558.26 s through disable and disconnect. [Parked view](../.arm-local/agent/final-1/final/001.jpg) still shows the tower.
- The user requested two more two-block floors. Jobs 63–107 added four blocks in five grasps, 45 completed jobs and 80 steps. Orange tilted despite a 9.4° contact in job 76. The [wrist frames](../.arm-local/agent/final-1/job-76/007.jpg) show the tilt. The arm set it down on open table, then regripped centrally at 9.3° in job 82. The last yellow lifted to a reported 23 mm on a 29 mm request before gaining height moving inward. The extension took 363.82 s from connection to the job 107 observation.
- Total through withdrawal **107 jobs, 200 steps, 11 grasps, 964.39 s wall time** including the gap between sessions. All jobs requested iPhone, workspace and wrist sampling. Contact readings were 9.1–9.7°. No limited jobs or tracking faults. The two fifth-floor seats at 90° requested [208, −5, 74] and [204, 42, 74] mm. RUA reported [206, −6.4, 70.7] and [201.9, 42.7, 70.7] mm. These are encoder-derived tool poses. The cameras establish the floor count.
- [Five-floor overhead](../.arm-local/agent/final-1/five-floors/000.jpg) · [Side](../.arm-local/agent/final-1/five-floors/001.jpg) · [Wrist](../.arm-local/agent/final-1/five-floors/002.jpg). Both existing time-lapse feeds under `.arm-local/timelapse/final-1/` advanced through frame 01106. RUA was connected with recording off.
- At verification the empty arm held to the side at [155, 127.9, 83.5] mm, powered with no interlocks. Normal disable returns over the stack at [221.9, −8.9, 61] mm, in the space occupied by the fifth floor. Homing deferred until clear.
- The user then requested a single centered green block across the fifth pair. Jobs 108–118 completed 19 steps. A hand near the cable prompted a stop after 109 and a camera check before resuming. Job 111 grasped green at 9.9°. The arm raised it moving inward, leveled above the stack and seated it at [206.5, 7.5, 86] mm on a [209, 6, 89] mm request at yaw 180°. Job 116 opened to 0.190 requested, 0.1859 reported. The [wrist view](../.arm-local/agent/final-1/obs-118/002.jpg) shows the centered crosspiece after the vertical lift. All 11 colored pieces placed in 12 grasps, 118 completed jobs and 219 steps in 1,126.50 s through that lift. A fist entered the work area for a requested celebration. The arm stopped above the stack without contact.
- After the hand and cable cleared, jobs 119–120 lifted to a reported 119.5 mm and withdrew to [167.3, 118.6, 105.6] mm. **Five complete pairs and a single green sixth level**, no loose colored blocks. All 120 stacking and withdrawal jobs completed, 222 steps, 12 grasps, 1,246.51 s wall time. [Final overhead](../.arm-local/agent/final-1/green-final/000.jpg) · [Side view](../.arm-local/agent/final-1/green-final/001.jpg).
- The iPhone recorded the [fist beside the stationary arm](../.arm-local/timelapse/final-1/iphone/01385.jpg). With the workspace empty, job 121 closed the jaws and tucked down. Job 122 raised them 59.8 mm in a separate air salute. RUA marked the target limited by 0.8 mm in planning and reported [154.4, 126.7, 138.7] mm for [155, 129, 142] mm. Reviewed all eight exported frames, export truncated. The [side time-lapse](../.arm-local/timelapse/final-1/workspace/01428.jpg) confirms the raised gripper clear of the tower. Both feeds advanced through 01438.
- Including the salute, 122 jobs (121 complete, one limited), 225 recorded steps, 1,276.74 s to the 15:03:17 SGT hold check. Stopped to the side, powered and connected with no interlocks. Home still intersects the tower. The arm is unsupported, so immediate torque off is unsafe.

## 2026-12-20 · 15:52 SGT · Flat house

**GPT-6.3 Astra via Codex (high reasoning, priority tier)** · Real SO-101 Jibnip · Workspace and wrist only, no iPhone · `.arm-local/agent/house-1/`

- [Starting scene](../.arm-local/agent/house-1/obs-start/000.jpg) showed loose blocks and no tower. The workspace camera tilted down during setup. Jibnip stayed disabled until the scene was visible again. A person repositioned loose pieces and adjusted the cable during the run. Stops followed hand or forearm sightings. RUA session recording was off.
- Jobs 1–40 placed the [blue base, two green walls and yellow roof base](../.arm-local/agent/house-1/obs-41/000.jpg). Both green pieces shifted during approach and required realignment. Job 21 reached a joint limit 2.7 mm short in planning. The arm withdrew before another approach. Job 50 requested [179, 94, 10] mm at yaw 150° and reported [176.2, 94.5, 9] mm for the orange slope. These are tool poses from joint readings. The [workspace after withdrawal](../.arm-local/agent/house-1/obs-52/000.jpg) shows five blocks placed. Jaw contact readings were 9.7°, 9.9°, 9.5°, 9.7° and 9.3°.
- At 16:02 SGT, 551.55 s after connection, job 55 lost the Feetech bus during the descent to [240, 182, 6] mm. The [exported frames](../.arm-local/agent/house-1/job-55/006.jpg) show the hub moving. Both cameras became unavailable. Stop returned the last tool reading [239.6, 178.5, 9.7] mm, jaws open. The disconnected controller could no longer confirm torque or position. At interruption there were 55 jobs, 53 complete, one limited and one interrupted, 82 recorded steps and six loose colored blocks. Reviewed the eight available frames for each stopped job. Both exports were truncated.
