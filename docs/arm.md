# Jibnip on this Mac

Double-click **Start Jibnip.command** in Finder and keep its terminal open. It starts the local Hebbian server, the [3D viewer](http://127.0.0.1:8793/viewer/) and the read-only display in [robot.html](../robot.html). Opening the HTML alone works as a guide. The launcher never requests motor power. The display reads RUA once per second. It hides readings older than four seconds. Always check the viewer and the hardware before touching the arm.

## This arm only

USB controller YOUR_SERIAL uses a private LeRobot profile. The generic registry can still say “unregistered”. The launcher checks the attached serial, port, torque, position mode, offsets and limits before starting a new server. Never reuse this arm’s profile on another arm.

The exact uploaded follower.json is in .arm-local/robots/so_follower/. The local profile in .arm-local/so101.toml uses the soft-gripper camera model inferred from the video, default joint signs and zero model offsets. Confirm these visually. The wrist input uses the USB identity 05a3:9230:USB2.0_CAM1. The workspace webcam has no serial number and uses macOS camera ID 0x13000012242a25. Keep it in the same dock port. If it moves, check system_profiler SPCameraDataType and update provisioning.cameras.workspace in the private main.json with the new USB CAMERA ID while the server is stopped. Use .venv/src/rua/target/debug/hebbian-rua-server camera devices to list devices and .venv/bin/rua camera list to check availability. The launcher does not select the Mac camera. The server uses .arm-local/server.json and .arm-local/store/controllers/main.json. Keep .arm-local private and backed up.

All six offsets and twelve limits matched on 20 December 2026. We changed only the stored P gains on motors 2 and 3 from 16 to 32, then verified both memory locks, torque off and all six PID triplets. The before.json and after.json files in .arm-local preserve the readings. To return a loaner, ask the owner about restoring the two previous gains. Changing them back will prevent this RUA version from starting control.

## Before any movement

Support the disabled arm and check each joint against the live 3D viewer. Compare the direction, wrist rotation and gripper travel. Stop on disagreement. Keep people clear and the physical cutoff accessible. Connect & Enable applies torque. Disable & Disconnect can open the gripper and move back to the saved starting pose before releasing torque. Stop arms interrupts motion. Keep the arm supported before any shutdown. macOS lacks Linux real-time scheduling, so controller cycles may run late. Never bypass a timing fault.

## Troubleshooting

- Run tools/arm list to find the adapter. With the server running, use tools/arm state for measured joints, mode and faults. Check .arm-local/server.log and .arm-local/viewer.log if the controls do not load.
- Only with RUA and setup stopped, tools/arm check reads the motor positions, torque and voltage directly. Do not reset or recalibrate this arm just because the shared registry has no entry.
- The local installation uses the ignored .venv directory, Python 3.14, Hebbian RUA 0.3.0, SO-101 setup CLI 0.1.9 and source revision e355e7e63ba29861c4d5cf6b7386dd0fd6083b11. A fresh clone needs a separate installation and its own private profile.
- To extend the guide, edit robot.html. To add read-only telemetry, update follow() in tools/arm_screen.py. Powered operation goes through the Hebbian viewer.

## Three live cameras

All three cameras run locally at 640 × 480. RUA requests 30 fps capture and limits conversion to 10 fps. The guide alternates JPEG requests at about 1.7 fps per feed. Freeze pauses only the pictures on that page. No history is recorded by the guide. Use the 3D viewer for control.

The installed media companion uses a local fix for nokhwa-bindings-macos 0.2.4. It keeps the selected resolution and frame rate from the same AVFoundation format. The patch is in tools/nokhwa-macos-format.patch. The patched crate lives in .venv/src/nokhwa-mac, separate from Cargo's shared cache. If rebuilding the companion from .venv/src/rua on this Mac, run the following together.

```bash
source ../../build-env
export LK_CUSTOM_WEBRTC="$(cd ../../mac-arm64-release && pwd)"
cargo build --offline -p livekit-cameras --config 'patch.crates-io.nokhwa-bindings-macos.path="../nokhwa-mac"'
```

Do not infer depth from these independent snapshots. For table coordinates, keep the webcam fixed and calibrate it against known points on the table. The wrist view changes when the arm moves.

## Paper framing and wrist check

Use landscape A4 on the table, with four rough dark dots near the corners. No ruler is needed. With opencv-python-headless and numpy installed, tools/paper.py checks for an unobstructed white outline and dot candidates once per dashboard refresh. It uses the outer corners for a nominal 297 × 210 mm plane and checks the dots only as landmarks. This is a framing aid. It cannot determine the base transform, object height or a safe grasp by itself.

The 6° wrist test moved from −109.34° to −104.33°. The initial pose was slightly past the calibrated lower command limit. HTTP 422 prevented returning to that exact angle. The replacement target −108.75° reached −108.46° before torque was disabled. Check measured starting poses against command limits before reusing them as targets.

## iPhone and idle sleep

The private controller profile selects this phone by its macOS Continuity Camera unique ID under provisioning.cameras.iphone. Camera list numbers can change. The A4 detector checks the table webcam first and tries the iPhone if the webcam misses the marks. The outline appears on the selected view. It never supplies a motor target. The local robot server requests camera access while running, even with the dashboard closed. Freeze affects display only. No iPhone microphone is configured.

Keep the phone locked in a stable landscape mount, rear cameras aimed at the work area. Leave USB-C connected and the Mac plugged in with its lid open. See [Apple’s Continuity Camera guide](https://support.apple.com/en-us/102546) for Trust, Resume and connection settings.

The tools/arm serve command starts caffeinate -di -w against its own PID before replacing itself with the server. Its idle system and display sleep assertions end with that server. This does not change global settings, override manual sleep or protect against a flat battery. Use pmset -g assertions to verify.

## Bench objective

Show a visible empty wrist bend and return, with video and measured angles. Next register paper coordinates to the arm and validate with a noncontact hover. Proposed demo target is three 3 cm lifts and controlled returns with one isolated light box. No key chain until the easier test is repeatable. The paper detector only locates the sheet in an image. The orbit and wrist previews on robot.html are offline and cannot power the arm.

## 20 December · Recorded wrist motion

A 10° wrist flex command over four seconds moved the encoder from −108.46° to −99.67°. A four-second return ended at −108.19°. Both RUA commands completed and the controller reported disabled, no active command and no fault. Four other joint readings were unchanged to 0.01° at the endpoints. The side webcam shows the motion in .arm-local/real-wrist.mp4. The 18° preview remains simulation only. No physical grasp or load test.

## Follow-up · 18° wrist command

The operator identified the apparent overhead object as background. The wrist moved from −108.19° to −90.88° and returned to −108.02°. Both four-second commands completed. The controller reported disabled with no active command or fault. The arm held no object. See .arm-local/wrist18.mp4 for the side view.

## Grip and high wrist sweep

Eight empty-jaw steps from 4.40% reached 33.44% and returned to 4.81%. The separate 40° command moved from −108.02° to −68.47° then −107.84°. Both tests ended disabled without faults. The side and iPhone videos are approximately synchronized, with missing JPEGs repeated. Use .venv/bin/python tools/iphone_video.py NAME SECONDS for bounded iPhone captures under .arm-local. No audio.

For the survey only, run .venv/bin/python tools/paper_measure.py .arm-local/iphone-survey.mp4 153 200 225 204 377 192 to reproduce manually selected image landmarks. 192 output frames had detected paper corners, including 163 distinct exposures. The 95th percentile maximum corner deviation was 1.44 pixels. This measures stability of the image outline, not robot registration accuracy. The iPhone sees the shadow instead of the actual fingers during this sweep. Do not use shadows as grasp coordinates.

## Coordinated reach and unloaded warm-up

The first reach unfolded the elbow and wrist before shoulder motion. A direct interpolation with the elbow folded produced a model self-contact between geometries 4 and 10, so it was discarded. The staged path returned via the same intermediate target. All four jobs completed. The warm-up repeated that reach twice with a pan and wrist roll sweep between them. Nine jobs completed, ending disabled without faults. The gripper was tested separately. This was a functional check within the tested path, not a maximum travel, speed, load or thermal test.

The local warm.log rows labeled holding are measured encoder readings. The endpoint errors subtract requested angles from measured angles. warm.jsonl contains timestamped controller samples taken around 10 Hz. Among 356 moving samples the largest observed commanded-to-measured joint difference was 1.36°. This is not a bound on unobserved transients. The videos dual-warm.mp4 and iphone-warm.mp4 are local only. Neither the tool model nor the camera shadow establishes a grasp pose in the paper frame.

## Pick pipeline · 20 December

**Measured on the real arm.** tools/pick.py sends Cartesian pose moves through rua job run. Each move took about 1–2.5 s and ended within about 3 mm of its target. Moves are logged in .arm-local/pick/moves.jsonl and frames are saved as .arm-local/pick/TAG-{wrist,iphone,workspace}.jpg. In the robot frame +x points forward toward the iPhone and +y points left. The base sits on a raised mount, so the fingertips touched the table at tool z ≈ −20 mm and RUA reported stopped_short. The default surface guard (surface_height_meters = 0) blocked the table, so .arm-local/so101.toml overrides [surface_guard]. It was −0.10 m for the table probe and has been −0.035 m since (active value; Fable notes this is about 15 mm below the real tabletop, so the guard does not stop table contact). Fingers-down poses were reachable only up to about z = 50–70 mm at x ≈ 200–260 mm. In the wrist camera, moving the gripper +x shifts objects down in the image, and moving +y shifts them right.

**Grasps.** Two grasps on the small clear pin box failed, and so did a six-point grid. After closing, gripper_opening reads about 0.004 whether or not anything is held, because the soft fingers squeeze flat. Do not use it as a grasp signal. The box has been dropped as a target.

**Grasp check (offline, no motion).** python3 tools/grasp_judge.py WRIST.jpg IPHONE.jpg, or a tag such as p1lift, sends both frames to OpenAI gpt-5.6-terra using OPENAI_API_KEY from .env. It returns held, confidence and a reason in about 1.6–2.3 s. It answered not held on try0, try1, try2, p1lift and p2lift, which match the failed grasps. On p2closed, taken with the gripper closed down at the paper, it answered held because the keychain filled the wrist view. Run it only on frames taken after the lift.

**Plan, not yet measured.** Next target: the keychain with the red rubber die. Hover, descend, close, lift, then run the grasp check on the post-lift frames.

## Speed, reach and Jenga · 20 December (afternoon)

Measured on the real arm:
- Batching moves into one `rua job` is the main speed win: 6 reaches took 5.7 s batched versus 10.2 s as separate jobs. Raising the profile limits (`.arm-local/so101.toml`: joint speed 2.5 → 3.5 rad/s, acceleration 5 → 10, jerk 80 → 160) saved about 1 s more. Following stayed fault-free. Zig-zag waypoints can't run continuously; RUA requires a stop at each reversal.
- The comfortable straight-down zone is an arc 170–260 mm from the base at about ±50°. The arm traced it in the air in 14 s.
- One sideways push of 70 mm at radius 280 mm moved a flat block about 5 cm, rotated it 90° and nudged a neighbour.
- Grasping a block in a touching pile failed: the wrist camera could not separate the blocks. tools/blk2.py does pale-block detection plus wrist-yaw alignment.

Simulated (Mac Mini MuJoCo, 13,680 trials; hack/SIM-JENGA-RESULTS.md on the Mac Mini). Success at 5 mm / 15 mm positional error:
- Knock down 5 pre-stood dominoes: 100% / 98.7%.
- Paddle-align 8 blocks: 100% / 100%.
- Closed-gripper push: 93% / 36%.
- Two-layer crosswise stack: 18% / 0%.
- Build 5 standing dominoes autonomously: 0%.

Plan: human stands the dominoes and the arm triggers them; the arm arranges blocks by pushing with a paddle. No autonomous stacking or domino building.

### Coloured blocks · real arm (20 December, late)
- Colour detection in the wrist camera works for red, yellow, green and blue (tools/blk2.py). The camera blows yellow faces out to white, and the desk reads as hue 0–15, so the ranges are tuned for that. Servoing converges in 4–10 steps.
- Grasp pixel at servo height z=20 is (385, 315). At 370–375 the fixed finger lands on the block edge.
- Stand-up by grabbing the end and lifting (the pivot): 1 of 4 on the real arm. Red stood once with a straight lift to z=38. Yellow was held (jaws 0.29) but leaned on red and fell back flat. Green: one miss with the finger on the edge, one hold dragged by an arc lift that hit the reach limit, and one hold (0.29) that stayed flat after a reversed arc.
- The jaw reading after closing is useful for flat blocks: about 0.29 means held, below 0.01 means missed.
- A standing block reaches tool z ≈ 55. Moves between blocks must travel at z ≥ 62 or they knock standing blocks over (this happened once).

### Correction (Neon review, from moves.jsonl): positional accuracy
Over 253 logged pose moves, the achieved tool position differs from the commanded one by a median 6.4 mm (p90 10.7 mm), with a median z droop of −4.5 mm. That is not the ~3 mm stated earlier. Seven moves failed at_joint_limit at r = 250–300 mm. Reviews: hack/EVAL-NEON.md, hack/EVAL-ASTRA.md, hack/MOTION-DIAGNOSIS.md.

## Hebbian recalibration (20 December, 13:29)

The arm was recalibrated with Hebbian's `so101 setup` 0.1.9 (soft gripper with camera). The setup files are in `~/Library/Application Support/so101-setup/arms/YOUR_SERIAL/`. The private profile `.arm-local/so101.toml` now uses that calibration (`.arm-local/robots/so_follower/so101_YOUR_SERIAL.json`), the measured joint offsets (+4.0°, −2.4°, −7.3°, +0.4°, +3.7°), the gripper sign and offset, and the open and closed gripper angles. The table guard and speed overrides are kept. The previous profile is `.arm-local/so101.toml.pre-hebbian-cal`. `tools/arm_screen.py` now checks the new calibration file. All six motors matched it, with torque off and 12.5 V. With the arm disabled after restart, the reported gripper direction and closed jaw matched the side and wrist cameras. No powered motion has been verified with this calibration yet.

Live control: GPT-6.3 Astra drives the arm through the `rua` CLI by itself, following `hack/RUA-AGENT.md`, and logs its runs to `hack/RUA-RUNS.md`. The viewer takes `OPENAI_API_KEY` from `.venv/src/rua/.env`, a copy of the project `.env` key, so RUA's own agent can run Astra.
