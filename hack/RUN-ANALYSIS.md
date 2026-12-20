# Jibnip · What held after withdrawal

20 December 2026, SGT · physical SO-101 · retrospective through the 14:30 rehearsal. [Live controller brief](RUA-AGENT.md) · [Original brief](RUA-AGENT.v1.md) · [Run notes](RUA-RUNS.md)

**Check the release and the exit separately.** Across the two towers the wrist frames show **11/11 lifts**, but only **9/11 placements held unaided** in the intended alignment. Yellow turned during opening. Red came off after opening. A job can complete in both cases. The highest-value check is the cable in the gap **before** descending. Verify the block again **after** withdrawal.

| Real run | Jobs / steps | Elapsed | What the cameras support |
|---|---:|---:|---|
| T · high, left | 52 / 72 | 519.23 s | Existing three-piece base, four new pieces in five grasps. [Three floors](../.arm-local/agent/tower-1/final/001.jpg), some overhang. Yellow needed a second try. |
| R · high, right | 47 / 108 | 478.25 s | Four pieces from T plus two loose yellows. [Six pieces standing](../.arm-local/agent/tower-2/obs-47/000.jpg), [side](../.arm-local/agent/tower-2/obs-47/001.jpg). Five placements held unaided. [A hand replaced red](../.arm-local/timelapse/tower-2/iphone/00385.jpg). Five colored pieces remained loose. |

Neither run demonstrates an unaided six-block tower from a completely scattered start. The next-run planning estimate is **about 6 minutes for six clean placements**, with at least one recovery worth budgeting for. No new robot test was run.

## A · Evidence and attempt ledger

All run paths below start at `.arm-local/agent/` unless stated. Job numbers are one-based, as are step references. T3→4 means seat in job 3 then close in job 4. A single number means the actions shared a job. For API logs, count only lines beginning `run_job`. Click an outcome to open its local evidence.

| Key | Request and result sources | Camera and timing sources |
|---|---|---|
| A | [13:32 run note](RUA-RUNS.md), 10 jobs / 11 steps, 97 s. Only images saved in `astra-1/` through `astra-13/`. | [Start](../.arm-local/agent/astra-1/000.jpg), `astra-7/`, `astra-13/`. Yaw and normalized jaw commands absent. |
| N | [native-astra-1.log](../.arm-local/agent/native-astra-1.log), 10 jobs, 94 s | `native-astra-1-verify/000.jpg` |
| J | `astra-jenga-1/move-N.json` and [results.json](../.arm-local/agent/astra-jenga-1/results.json) jobs array, 10 jobs, 101.5 s | `graspcheck/`, `lift/`, `job-5/`, `released/`, `final/` under the same directory |
| F | [native-astra-jenga-fast.log](../.arm-local/agent/native-astra-jenga-fast.log), 14 jobs, 135 s | `native-jenga-verify/000.jpg` and `001.jpg` |
| T, R | `tower-1/`, `tower-2/`, paired `move-N.json` and `result-N.json`. [T summary](../.arm-local/agent/tower-1/run.json). R6 uses `error.record`. | `obs-N/000.jpg` overhead, `001.jpg` side, `002.jpg` wrist. `job-N/` exports interleave cameras. `final/` after homing. Wall times from [run notes](RUA-RUNS.md). |
| B1–B4 | `bench/` [run1-low.log](../.arm-local/agent/bench/run1-low.log), [run2-medium.log](../.arm-local/agent/bench/run2-medium.log), [run3-low.log](../.arm-local/agent/bench/run3-low.log), [run4-medium.log](../.arm-local/agent/bench/run4-medium.log) | `bench/after1/` through `after4/`, overhead/side only. [Summary](../.arm-local/agent/bench/summary.txt). |

**Coverage.** 180 raw jobs, 303 requested steps, 300 recorded. Adding A gives 190 jobs including those known only from notes. Terra and the rejected ultrafast invocation made zero attempts. Count a close intended to lift, including a miss or regrasp, and an opening intended to place, including a failed placement. F10's empty closure for pushing, approach openings, nudges and the human reset are excluded. The tables pair **21 pickup attempts with 20 release attempts**. B1's first pinch had no placement. Three pickups (N7, B1·3/5) and five releases (N10, B1·7, B3·11, B4·21, R5) lack an event pose in the saved results.

**Reading the tables.** `x,y,z @yaw` is tool mm and jaw yaw in degrees, rounded to 0.1° for reported poses. Fractions are requested `gripper_opening`, followed by measured jaw angle in degrees. Caps are requested joint °/s for the final descent, jaw and, for picks, initial lift. `d` means unspecified in the request. A dash or `?` means unavailable. Floor 1 is the tabletop layer.

- The pickup pose is the last move before closure. The contact record usually keeps only the angle. For release use the jaw-step pose when saved, otherwise **P** marks the immediately preceding seat pose, with no intervening motion. A is as summarized in the run note. Its 1.7° target corresponds to roughly 0.085 by linear interpolation between the saved profile limits −9.31° and 120.24°. This fraction is inferred. A batched final lift cannot supply an omitted contact pose. For example [R5](../.arm-local/agent/tower-2/result-5.json) gives z 54.5 after withdrawal, with no seat XYZ.
- N, F and B have verification stills only. Their images establish the **end state**. Intermediate events are inferred from jaw readings, job descriptions and subsequent actions. The same final image may appear on both attempts. RUA estimates tool pose from encoders. No independent measurement of fingertip height, block coordinates, grip force or speed was recorded.

### Grasp attempts (21)

| Pose → grip | Piece | Requested | RUA before grip | Open → close / jaw ° | Caps ↓/grip/↑ | Lift z req → RUA | Evidence |
|---|---|---|---|---|---|---|---|
| A | blue | 249,-190,10 @? | 242.8,-188.8,1.6 @? | ? → ≈.085 inferred / 9.7 | — | 36 → 27.4 | [In jaws on lift](../.arm-local/agent/astra-7/002.jpg) |
| N7 | yellow | 77,254,3 @119 | — | .46 → .02 / 9.7 | 35/75/50 | 49 → 38.4 | [Moved inside, lift inferred](../.arm-local/agent/native-astra-1-verify/000.jpg) |
| J4→5 | yellow | 179,2,3 @194 | 176.1,1,2 @194.0 | .27 → .025 / 9.7 | 18/42/35 | 55 → 49.5 | [Flat in jaws](../.arm-local/agent/astra-jenga-1/lift/002.jpg) |
| F4→5 | blue | 188,105,-5 @174 | 188.4,108.1,-2.8 @174.3 | .39 → .04 / 9.3 | 55/65/68 | 71 → 63.6 | [Transferred, lift inferred](../.arm-local/agent/native-jenga-verify/000.jpg) |
| T3→4 | yellow | 278,53,6 @61 | 277,51.2,4.2 @61.2 | .26 → .035 / 9.2 | 16/35/31 | 57 → 49.5 | [Flat lift](../.arm-local/agent/tower-1/obs-4/002.jpg) |
| T12→13 | yellow again | 212,-121,23 @100 | 210.4,-119.1,20.5 @100.5 | .265 → .065 / 9.3 | 12/23/18 | 47 → 37.7 | [Regripped on F2](../.arm-local/agent/tower-1/obs-13/002.jpg) |
| T20→21 | red | 208,35,6 @68 | 205.9,35.7,5.3 @68.2 | .215 → .07 / 9.1 | 13/27/33 | 66 → 59 | [Cleared blue](../.arm-local/agent/tower-1/obs-21/002.jpg) |
| T30→31 | orange | 234,107,4 @66 | 231.6,106.6,3.6 @65.9 | .25 → .075 / 9.3 | 10/29/35 | 70 → 59.6 | [Held through lift](../.arm-local/agent/tower-1/obs-31/002.jpg) |
| T40→41 | green | 237,137,9 @266 | 227,131.1,6 @265.7 | .26 → .07 / 10 | 14/27/32 | 63 → 58.2 | [Held, lead low](../.arm-local/agent/tower-1/obs-41/002.jpg) |
| B1·3 | blue tip | 238,-17,1 @86 | — | .4 → 0 / -7.7 | 65/d/65 | 54 → 46.2 | [Likely empty, retry follows](../.arm-local/agent/bench/after1/000.jpg) |
| B1·5 | blue again | 211,-16,-11 @86 | — | .46 → 0 / 9.1 | d/d/75 | 53 → 46.6 | [Transferred, lift inferred](../.arm-local/agent/bench/after1/000.jpg) |
| B2·3→4 | yellow | 175,-74,0 @-4 | 173.2,-74.3,-0.2 @355.9 | .48 → .03 / 9.5 | 60/70/75 | 60 → 54.2 | [Transferred, lift inferred](../.arm-local/agent/bench/after2/000.jpg) |
| B3·7→8 | red | 153,154,1 @124 | 152.6,151.7,1.6 @124.2 | .55 → 0 / 1.5 | 65/d/d | 47 → 39.6 | [Atypical pinch, ends on edge](../.arm-local/agent/bench/after3/000.jpg) |
| B4·10→11 | yellow | 82,222,4 @153 | 83.8,219.8,4.1 @153.5 | .36 → 0 / 4.4 | 65/d/80 | 78 → 68 | [Suspect pinch, retried](../.arm-local/agent/bench/after4/000.jpg) |
| B4·17→18 | yellow again | 293,-8,3 @277 | 290.7,-9.4,2.4 @277.0 | .33 → .04 / 9.5 | 65/d/65 | 45 → 34.5 | [Contact, no sustained bridge](../.arm-local/agent/bench/after4/001.jpg) |
| R2→3 | orange F3 | 220,-141,37 @30 | 218.7,-138.1,32.9 @30.7 | .245 → .075 / 9.3 | 12/26/26 | 78 → 73.9 | [Removed from top](../.arm-local/agent/tower-2/obs-3/002.jpg) |
| R7→8 | green F3 | 263,-109,37 @30 | 260.3,-108.8,34 @30.5 | .245 → .075 / 9.9 | 11/26/18 | 57 → 52 | [Short lift clear](../.arm-local/agent/tower-2/obs-8/002.jpg) |
| R17→18 | yellow F2 | 229,-113,21 @300 | 224,-111.6,17 @300.1 | .25 → .075 / 9.1 | 12/26/29 | 69 → 61.9 | [Removed after yaw flip](../.arm-local/agent/tower-2/obs-18/002.jpg) |
| R27→28 | red F2 | 248,-160,23 @133 | 245.9,-159.4,20.5 @132.6 | .25 → .075 / 9.1 | 11/26/14 | 37 → 31.7 | [Lifted off old base](../.arm-local/agent/tower-2/obs-28/002.jpg) |
| R36→37 | yellow A | 230,-23,6 @75 | 228.8,-21.1,5.5 @75.0 | .255 → .075 / 9.7 | 11/26/32 | 78 → 70.1 | [Flat lift](../.arm-local/agent/tower-2/obs-37/002.jpg) |
| R43→44 | yellow B | 278,12,6 @43 | 274.6,15,1.7 @43.2 | .25 → .075 / 9.5 | 10/26/30 | 63 → 51.8 | [Flat lift at outer reach](../.arm-local/agent/tower-2/obs-44/002.jpg) |

### Placement attempts (20)

| Pose → open | Piece | Requested | RUA | Opening / jaw ° | Caps ↓/open | Evidence after release |
|---|---|---|---|---|---|---|
| A | blue F1 | 221,-117,6 @? | 217.2,-117.1,4.9 @? | — | — | [Flat inside by green](../.arm-local/agent/astra-13/000.jpg) |
| N10 | yellow F1 | 183,-6,6 @194 | — | .27 / 24.2 | 32/40 | [Flat inside](../.arm-local/agent/native-astra-1-verify/000.jpg) |
| J8→9 | yellow F2 | 251,-64,21 @158 | 244.9,-60.2,17.1 @158.7 | .255 / 22.4 | 12/18 | [Spans green and blue](../.arm-local/agent/astra-jenga-1/final/000.jpg) |
| F8→9 | blue F2 | 279,-73,19 @160 | 275.9,-72.2,15.9 @160.4 P | .28 / 25.3 | 35/d | [Blue flat, yellow on edge](../.arm-local/agent/native-jenga-verify/000.jpg) |
| T8 | yellow F2 | 220,-116,21 @120 | 216.2,-116.4,16.8 @119.6 | .235 / 19.8 | 9/15 | [Twisted, green moved](../.arm-local/agent/tower-1/obs-9/000.jpg) |
| T15→16 | yellow F2 | 211,-117,26 @120 | 208.3,-113.5,23.8 @120.0 | .205 / 16.2 | 9/12 | [Squared on retry](../.arm-local/agent/tower-1/obs-17/000.jpg) |
| T24→25 | red F2 | 244,-156,27 @120 | 240.2,-152.8,19.3 @119.8 | .193 / 14.6 | 11/12 | [Parallel to yellow](../.arm-local/agent/tower-1/obs-26/000.jpg) |
| T34→35 | orange F3 | 222,-141,43 @30 | 217.8,-140,35.7 @30.2 | .197 / 15.2 | 12/11 | [Spans red and yellow](../.arm-local/agent/tower-1/obs-36/000.jpg) |
| T49→50 | green F3 | 263,-109,44 @30 | 260.6,-108.9,39.1 @30.5 | .188 / 14 | 11/10 | [Stood, some overhang](../.arm-local/agent/tower-1/final/000.jpg) |
| B1·7 | blue F1 | 261,36,-8 @90 | — | .38 / 38.3 | 60/d | [Flat, withdrawal limited](../.arm-local/agent/bench/after1/000.jpg) |
| B2·7→8 | yellow F1 | 231,-17,3 @92 | 225.4,-17.6,1.2 @91.9 P | .32 / 30.5 | 60/60 | [Flat and parallel, gap visible](../.arm-local/agent/bench/after2/000.jpg) |
| B3·11 | red F2 | 211,7,19 @190 | — | .44 / 46.3 | d/d | [On edge, blue skewed](../.arm-local/agent/bench/after3/000.jpg) |
| B4·14→15 | yellow F2 | 257,-2,24 @200 | 251.3,-0.2,22.8 @199.5 P | .26 / 22.9 | 60/55 | [Miss inferred from reacquisition](../.arm-local/agent/bench/after4/000.jpg) |
| B4·21 | yellow F2 | 228,3,21 @198 | — | .24 / 20.4 | 60/d | [Stack down, loose cable](../.arm-local/agent/bench/after4/001.jpg) |
| R5 | orange F1 | 224,153,10 @90 | — | .195 / 14.9 | 11/11 | [Flat near outline](../.arm-local/agent/tower-2/obs-5/000.jpg) |
| R10→11 | green F1 | 223,109,11 @90 | 221.4,106.6,9.3 @90.3 P | .187 / 13.9 | 12/10 | [Parallel base](../.arm-local/agent/tower-2/obs-11/000.jpg) |
| R23→24 | yellow F2 | 260,115,28 @0 | 253.5,115.2,23 @0.4 P | .19 / 14.2 | 12/10 | [Across both](../.arm-local/agent/tower-2/obs-24/000.jpg) |
| R32 | red F2 | 215,126,27 @3 | 212.5,124,26.2 @2.5 | .19 / 14.4 | 9/10 | [Off on withdrawal, human reset](../.arm-local/agent/tower-2/job-33/005.jpg) |
| R39→40 | yellow A F3 | 246,146,44 @92 | 241.7,147.3,39.3 @92.0 P | .191 / 14.5 | 10/10 | [First top held](../.arm-local/agent/tower-2/obs-40/000.jpg) |
| R46→47 | yellow B F3 | 248,110,44 @92 | 246.8,106.6,41.7 @91.3 P | .19 / 14.4 | 10/10 | [Stood, slight offset](../.arm-local/agent/tower-2/obs-47/000.jpg) |

### What to request on this arm

**Grasp depth by presentation.** The six loose tower pickups have median requested z 6, median reported z 4.75. The pickup face and floor are more useful than color. Yaw is the logged jaw orientation. Block heading was never measured independently. Here each entry is `requested yaw° · requested z → reported z`. A 180° flip preserves the closing axis but swaps finger and cable clearance.

| Presentation | Successful tower lifts | Depth evidence in mm |
|---|---:|---|
| Flat, oblique short-axis grips on table | 5 | 43° · 6 → 1.7, 61° · 6 → 4.2, 66° · 4 → 3.6, 68° · 6 → 5.3, 75° · 6 → 5.5 |
| Flat, near 90° axis on table | 1 | 266° · 9 → 6.0. B1 also used 86°, with no saved seat pose. |
| Flat crosspiece already on F2 | 3 | 100° · 23 → 20.5, 133° · 23 → 20.5, 300° · 21 → 17.0 |
| Flat top already on F3 | 2 | 30° · 37 → 32.9 and 34.0 |
| Edge or tilted | 0 established clean transfers to a flat layer | B3 and B4 first pinch readings 1.5° and 4.4° are warnings. No proven depth for this case. |

Other table evidence includes J at 194° (3 → 2), B2 at −4° (0 → −0.2) and F at 174° (−5 → −2.8). B1 changed both depth and XY on retry. These isolated cases don't justify chasing negative z. A missing broad face or unclear finger clearance calls for a different approach.

**Placement by floor.** Use the nine placements that survived withdrawal in alignment. The measured subset excludes R5's omitted seat. The first yellow at T8 still rested on the base but needed rework. R32 red came off during withdrawal. Both remain in the attempt ledger.

| Floor | Held / tries | Successful requested z | RUA z, mm | Yaw and spacing evidence |
|---|---:|---|---|---|
| 1 | 2/2 | 10, 11 | —, 9.3 | R 90° pair, 44.0 mm between requested XYs |
| 2 | 3/5 | 26, 27, 28 | 23.8, 19.3, 23.0 | T 120° pair, 51.1 mm. R 0° yellow. The 3° red was reset by hand. |
| 3 | 4/4 | 43, 44, 44, 44 | 35.7, 39.1, 39.3, 41.7 | T 30° pair, 52.0 mm. R 92° pair, 36.1 mm. Both tops have some offset. |

Those distances are Euclidean **tool request** separations. The contact point along each block varies. For a neat layer, compare the visible ends and gap using a nearby block width. About two widths center to center leaves about one width of gap. Never infer block separation from the two tool requests alone. Use 90° → 0° → 92° on the right or 120° → 30° on T's existing base **only when the live support axes match**.

**Jaw and speed.** All 11 tower grasps stopped short at 9.1–10.0° (median 9.3°) and lifted visibly. R's six all used 0.075 at 26°/s after opening 0.245–0.255. The measured 9° is a contact cue, distinct from a target fraction. T/R final pickup caps were 10–16°/s, first lifts 14–35°/s, including short edge lifts. Carry example R38 used 40 then 32°/s. Successful final placements used 9–12°/s down and **0.187–0.205 at 10–12°/s** to open (median 0.191, measured 13.9–16.2°, median 14.5°). That opening/speed band yielded 9/10 unaided, including the cable loss as a failure. The 11th release was T8. J's isolated bridge succeeded even at 0.255. The small samples cannot isolate width, contact height, alignment and speed.

### Tool error after calibration

Signed error = **reported − requested**, in mm. Use the shortest signed yaw difference modulo 360°. Median distance is the median of individual 3D norms. P90 uses nearest rank. For general motion include only `move_to_pose` records marked `reached` with their own `achieved` pose. Do not pair a gripper's in-motion snapshot with a simultaneous arm target. The event subsets below use the rows above and can overlap the general sample.

| Sample | n | Median ΔX | ΔY | ΔZ | Median yaw error | Median / p90 distance |
|---|---:|---:|---:|---:|---:|---:|
| All raw runs, saved reached moves | 164 | −2.50 | 0.00 | −4.15 | +0.01° | 5.9 / 9.4 |
| T + R, saved reached moves | 92 | −2.70 | +0.40 | −4.40 | +0.02° | 5.8 / 8.9 |
| T + R, last pose before close | 11 | −2.10 | +0.70 | −2.50 | +0.16° | 3.5 / 6.6 |
| T + R, first loaded lift | 11 | −3.40 | +0.40 | −7.10 | +0.04° | 8.2 / 11.6 |
| T + R, all openings with pose | 10 | −3.25 | +0.15 | −4.45 | +0.03° | 5.6 / 8.5 |
| Held F2/F3 openings | 7 | −3.80 | +1.00 | −4.90 | +0.04° | 6.5 / 9.2 |

- For a **new desired tool pose**, try +2 mm in X at pick, +3–4 mm in X on an upper release. Verify visually. Small samples even reverse Y bias between T's four good releases (+2.1) and R's four with poses (−1.1). No universal Y or yaw shift. T/R absolute yaw error p90 was 0.93°. Don't add an offset to an already proven request.
- Loaded lifts finished 4.1–11.2 mm low. [R44](../.arm-local/agent/tower-2/result-44.json) requested 63, got 51.8. Allow roughly 12 mm for observed loss **in addition to** needed clearance when previewing a lift. This is a planning allowance, never a guarantee. [T40](../.arm-local/agent/tower-1/result-40.json) even reported `reached` at ΔX −10 and ΔY −5.9. Check the actual held block and route.
- Between the previous saved job and final seating, change in X error was **−4 to +5 mm**, median +0.35 across T3/12/20/30/40 and R2/17/27/36/43. Excluded R7 because R6 was limited. Some pairs also changed aim or yaw. Don't import a fixed 2 mm descent correction.
- [MOTION-DIAGNOSIS.md](MOTION-DIAGNOSIS.md), [EVAL-ASTRA.md](EVAL-ASTRA.md) and [arm.md](../docs/arm.md) describe earlier drift, contacts and a 6.4 mm median over 253 moves. Those precede Hebbian's 13:29 calibration. The saved profile `.arm-local/so101.toml` records the −35 mm guard and reversion to default speed. Older scripts, simulation rates and old jaw fractions are outside these statistics.

### Where the time went

**Zero observation-only robot jobs in 180 raw requests.** 175 contained a pose and five were jaw-only releases (J9, T16/25/35/50). A's ten requests are missing. Of 123 jobs with purpose strings, 16 start with “inspect”, “check”, “locate”, “survey” or “sight” (T 7, N 2, F 2, B1–4 1/1/1/2). All moved or attempted motion. J and R lack purpose text. The API logs contain one explicit `observe_robot` (B4) and four previews (two each F and B4). Implicit camera reads and model image views cannot be counted from these logs.

| Saved sets outside job exports | Jobs | Sets | Beyond one start, one per job and one final | Where to look |
|---|---:|---:|---:|---|
| A | 10 | 13 | 1 by subtraction | `astra-1` to `astra-13`. Job mapping unknown. |
| J | 10 | 15 | 3 | `check`, `check2`, `beforecarry`. Hands during setup. |
| T | 52 | 62 | 8 | `ready`, `clearance-20`, `clearance-20b`, `red-clear`, `exit-check`, `before-home`, `home-clearance`, `home-check-2` |
| R | 47 | 62 | 13 | `check`, `yellow-clear`, `hold-1` to `hold-6`, `reassess`, `after-fix`, `clear-check`, `clear-check2`, `clear-check3` |

**25 extra sets include clearance and hold checks.** T and R each saved 186 stills outside exports. Their 7 and 11 job exports add 56 and 88 sampled frames. J adds one eight-frame export. Several cover only overhead motion. A folder count measures saved observations, never the number of times a model read an image.

Among the 21 T/R extra sets I found **two visually redundant candidates** by comparing each to its previous set without an intervening job. Fewer than 0.5% of grayscale pixels changed by more than 30/255 in **both fixed cameras**. T `clearance-20b → red-clear` (0.07%, 0.28%, 3.03 s) and R `obs-19 → yellow-clear` (0.27%, 0.33%, 4.63 s). The first followed a visible arm in [T20](../.arm-local/agent/tower-1/obs-20/001.jpg). Neither is proven wasted. A visual similarity test cannot certify clearance. Don't cut a human, cable, stale-view or home check to recover a few seconds.

**Time spent on corrections and repeated approaches.** Times below are differences between local `000.jpg` modification times. They include reasoning, transport and review. They are neither actuator durations nor guaranteed savings.

| Interval | Jobs / steps | Elapsed | Decision for next run |
|---|---:|---:|---|
| T9 → T17, resquare yellow | 8 / 11 | 55.5 s | Prevent the twist. T10–16 alone cost 7 jobs and 49.3 s. |
| T44 → T47, unwind green | 3 / 5 | 34.2 s | Choose cable-clear yaw at the first hover. Keep the recovery if the lead is low. |
| R12 → R17, yellow pickup | 5 / 10 | 42.5 s | Cable across jaw at R13. Move clear before swapping 120° → 300°. Inspect at hover first. |
| R19 → R21, opposite release approach | 2 / 5 | 25.7 s | Compare both sides before committing. R changed 180° → 360° over open space. |
| R33 → R35, red reset and hold | 2 / 5 plus pause | 67.7 s | R34 → `clear-check3` accounts for 43.7 s. Keep every necessary hold. |
| R40 → R47, loose yellow to top | 7 / 15 | 53.6 s | R41 hover, 42–43 align, 44 close/lift, 45 transfer, 46 seat, 47 open/clear. A realistic clean cycle. |

T used **35 single-step jobs** out of 52 (1.38 steps/job). R used **8** out of 47 (2.30 steps/job). T34–36 took three decisions for final descent, opening and exit. R39–40 handled both descent stages, opening and exit in two. T29→30 and R42→43 were small 4.1 and 5.7 mm endpoint changes but also adjusted grip depth or centering. Merge only if the first view already resolves the geometry. B4 spent ten jobs reaching the first close and another six after the failed first release. Prefer a different isolated piece early.

### Low versus medium benchmark

| Effort | Tasks | Seconds | Jobs / stops | Calls | Outcome |
|---|---|---:|---:|---:|---|
| Low | B1 base, B3 crosspiece | 66 + 94 = 160 | 18 / 2 | 20 | Base placed on retry, crosspiece on edge |
| Medium | B2 base, B4 crosspiece | 76 + 196 = 272 | 29 / 1 | 34 | Parallel base, failed second crosspiece and retry |

Different tasks, different starting geometry. B4 inherited B3's skew and edge-standing red. These four sequential runs cannot isolate reasoning effort. Use the high-effort towers as examples of the decisions that worked.

## B · Failure catalogue

The raw phases show **nine stopped jobs** across 180, including six joint limits (N3, N5, F9, B1·7, B4·15, R6), two tracking trips (N1, N8) and one motion stopped short (B3·5). These are separate from jaw contact. The original N note groups all four as shoulder tracking errors. The job results below supersede that diagnosis. For failures with only final stills, the physical contact mechanism remains uncertain. The rules prevent repeating the observed decision or contain its consequences.

### Contact, orientation and cable

| Failure and evidence | Diagnosis | Rule for the next live decision |
|---|---|---|
| T8 yellow. [Before](../.arm-local/agent/tower-1/obs-7/002.jpg), [turn starts](../.arm-local/agent/tower-1/job-8/005.jpg), [after](../.arm-local/agent/tower-1/obs-8/002.jpg), [retry](../.arm-local/agent/tower-1/obs-17/000.jpg). | Final low sideways adjustment from [224,−121,24] to [220,−116,21]. Tool z 16.8 at opening. Yellow turned and green shifted during a 0.235 opening at 15°/s. Exact contact force unknown. | Finish XY and yaw while clear. For a similar F2 seat use z 26–28 and open near 0.190 at 10°/s. If skewed, regrasp and raise before rotating. T13–16 worked at z 26, 0.205, 12°/s. |
| T44 green [lead beneath block](../.arm-local/agent/tower-1/job-44/006.jpg), [T47 clear](../.arm-local/agent/tower-1/obs-47/002.jpg). R13 [lead across gap](../.arm-local/agent/tower-2/obs-13/002.jpg). | A 180° yaw change moves the cable to the other side of the closing axis. Both were recoverable near misses. R13 reached z 20.5 but no close followed. | If the lead crosses the work, stop the descent. Back off only if free, preview both equivalent axes, turn high over clear space, then reacquire. T45–47 used 210° → 30°, R14–18 used 120° → 300°. |
| R30–33 red. [At hover](../.arm-local/agent/tower-2/obs-30/002.jpg), [seated](../.arm-local/agent/tower-2/obs-31/002.jpg), [open](../.arm-local/agent/tower-2/obs-32/002.jpg), [withdrawal](../.arm-local/agent/tower-2/job-33/005.jpg), [off](../.arm-local/agent/tower-2/obs-33/002.jpg). | Loop already visible beside fixed tip at z 41.5. Red remained between the fingers after opening to 14.4°, then moved with the loop on vertical withdrawal. Strong evidence of snagging despite correct release settings. | **Veto at R30**, before lowering further. Inspect the entire exit corridor. If already tangled, hold and resolve the obstruction before moving. An open jaw and a vertical rise alone do not prove release. |
| R33→34 reset, [timelapse 00385](../.arm-local/timelapse/tower-2/iphone/00385.jpg), [job 34](../.arm-local/agent/tower-2/job-34/003.jpg), [hold](../.arm-local/agent/tower-2/hold-1/001.jpg). | Human placed red back. Hands were still present during the next job. The run notes put the hold instruction after that job began. T20 also shows a forearm. | Stop active motion on intrusion or hold. Never launch from a stale frame during a reset. Respect the hold, reassess people, wire, stack and feedback before resuming. Credit the hand placement as assistance. |
| F8–14 [side](../.arm-local/agent/native-jenga-verify/001.jpg) and [overhead](../.arm-local/agent/native-jenga-verify/000.jpg). | Neighbor yellow ended on edge. F9 purpose calls it shifted already. The exact instant is unavailable. Close spacing, low seat (15.9) and 0.28 opening left little margin. F11–14 used closed tips without restoring the broad face. | Reserve space for both tips. Stop when the neighboring block moves. Withdraw clear, regrasp and reseat flat. No repeated sideways nudges. |
| B1·3 empty pinch. [Final only](../.arm-local/agent/bench/after1/000.jpg). | Exposed-end attempt reached −7.7°. B1·4–5 moved inward and deeper, then hit 9.1°. A 27 mm change in requested X accompanied the depth change. | Center on supported length with both long faces visible at depth. A near-empty angle requires visual reassessment before any transfer. Don't copy the −11 mm retry as a depth rule. |
| B2 claimed 50 mm. [Overhead](../.arm-local/agent/bench/after2/000.jpg). | Run notes say nearly touching. In the 640×480 frame, along `y ≈ 170 − 0.34(x − 317)`, yellow occupies x≈305–330 and blue 354–373. About 23 uncolored columns separate them. Center separation is ~46 columns against a mean width of ~23. Consistent with two widths. Exact mm unverified. | Report flat, roughly parallel, visible gap. Measure in local block widths or leave metric spacing unknown. Don't diagnose B3 solely from an alleged B2 spacing error. |
| B3·2–11. [End on edge](../.arm-local/agent/bench/after3/000.jpg), [side](../.arm-local/agent/bench/after3/001.jpg). | Agent described displacement, a standing block and a tilted crosspiece. B3·5 stopped 15.8 mm short, B3·6 mentions a nearby hand. The 1.5° close was atypical. Red was released at requested z 19 with 0.44 opening. Blue turned. The exact strike was not recorded. | Stop for people or unexplained resistance. Do not carry an edge grip onto a tower. Re-establish the broad face and a normal held view, then check both supports. |
| B4·1–15. [Log](../.arm-local/agent/bench/run4-medium.log), next job explicitly reacquires yellow beside supports. | B4 inherited a bad base despite the task description. Repeated alignment, 4.4° grip, 0.26 opening at 55°/s, limited retreat. No saved intermediate frame isolates the first miss. | Check the inherited stack before choosing another piece. Reject an uncertain pinch after the test lift. Rebuild shifted supports before another bridge. |
| B4·16–21. [End overhead](../.arm-local/agent/bench/after4/000.jpg), [side](../.arm-local/agent/bench/after4/001.jpg). | Second close reached 9.5°. B4·20 describes separated supports and displaced red. B4·21 combined descent, 0.24 opening and withdrawal near a loose cable. Four pieces ended apart. No proof that cable alone caused collapse. | A sound grip cannot repair a bad base. Veto stacking when either bearing is gone, the lead hangs low or a neighbor is displaced. Split descent from opening and inspect. |
| T and R top offset. [T](../.arm-local/agent/tower-1/final/000.jpg), [R](../.arm-local/agent/tower-2/final/000.jpg). | Standing, with imperfect end alignment. Tool yaw followed the goal closely. Tool XY and piece center differ with grasp location. | Check end overlap against both supports and compare both long edges at hover. Adjust high, verify again when clear. Distinguish a standing tower from a neat one. |

### Stops, limits and non-starts

| Saved job or event | What the record shows | Prevention or containment |
|---|---|---|
| N1 and N8 | Shoulder_lift 0.247 rad vs 0.246 allowed at 200.5°/s. Wrist_roll 0.153 vs 0.152 at 75°/s on carry. Both partial. | Keep default profile. Shorten and slow the offending segment after inspection. Split large wrist rotations. A 60–90°/s cap alone would not have prevented N8. |
| N3 and N5 | At [128,243,14] @74 and [116,252,48] @87 the solver reported 34.7 and 4.3 mm shortfalls. N5 step 2 never ran. | Preview both pickup and upward escape, including yaw. Reacquire after any limited move. Never assume an unexecuted step cleared the piece. |
| F9, B1·7, B4·15 | Joint-limited exits targeting [278,−73,58] @160, [160,0,102] @90, [257,−2,85] @200. Final reported z 52.2, 92.1, 80.0. Each had already opened. | Preview the retreat too. If limited, determine which steps ran. Verify the piece before another command. Shorten the rise and move inward only after clear. |
| R6 [result](../.arm-local/agent/tower-2/result-6.json) | [259,−112,65] @30 limited. Solver predicted [257.9,−111.4,63.8]. RUA reported [256.9,−109.6,58.4]. | Don't conflate projection and feedback. R8 lifted to requested 57, reported 52. R9 then gained height moving inward via [238,−73,76] @39. |
| B3·5 | Motion stopped short at [159,132,13.6] for [149,128,2]. RUA suspected obstruction. Specific object unknown. | Stop and inspect both tips, scene and people. Do not force the missing distance or close at this pose. |
| Terra and [ultrafast](../.arm-local/agent/native-astra-jenga-ultrafast.log) | [Terra final](../.arm-local/agent/terra-2/000.jpg) unchanged, no eligible target chosen, reach never measured. Unsupported inference mode rejected before motion. | Preview a plausible isolated target and lift before declaring it unreachable. Skip if conditions fail. The recorded reference agent accepted fast. Exclude both from grip counts. |

## D · Forecast for the next take

**Plan for 36–42 jobs, about 5:38–6:31 clean** (central estimate 6:04) for six pieces, assuming reachable, separated stock, clear lead and no interruption. This is 5–11 fewer jobs and **18–29% less time** than the assisted 7:58. It includes the absence of a pause, so it overstates the gain from batching alone. A regrasp like T's adds about 56 seconds. Additional cleanup, inaccessible stock and human holds are outside this estimate.

- R's `check/000.jpg` to `obs-47/000.jpg` spans 457.02 s. Excluding only the 43.71 s from `obs-34` to `clear-check3` gives 8.79 s/job over 47 jobs. Retain 21.23 s for the balance of the reported session. At that pace, 6–7 decisions per piece gives 338–391 s. Compared with R without that pause (435 s), the modeled saving is about **10–22%**. Quick checks against real cycles are R1–5 at 47.3 s from `check` and R41–47 at 53.6 s.
- **Reliability scenario.** On first attempts 8/10 distinct placements held unaided (T 3/4, R 5/6). If the new checks prevent just one of the two observed errors per ten similar attempts, the working target is 9/10, or ~5.4 first-pass holds per six versus 4.8. Budget one correction. There is no measured probability of six straight successes. The two runs share blocks and starting geometry.
- Score the next take separately on first-pass holds, regrips, manual interventions, three stable floors after withdrawal and homing, alignment, remaining loose pieces and wall time. Keep the clock running through holds. A clean six-piece tower and a completely cleared table are separate results.

