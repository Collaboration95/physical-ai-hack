# Jibnip demo

From this directory run `node server.mjs` with Node 22.12 or newer and open http://127.0.0.1:8796/. No server packages are required. Send starts a 22-second browser animation. The local server emits planning and per-block events over SSE. This accelerated playback uses the final-1 recording. It is independent of the current physical arm.

The server listens on loopback. Keep JIBNIP_LIVE unset for the demo. Only an explicit value of 1 inherited by the server process enables Codex dispatch. In that mode, voice fills the draft for review, Send starts an agent, and the page shows the session ID when Codex reports one. An agent exit is not evidence of physical task completion. Closing a browser does not stop an agent.

The interactive page requests overhead (iphone), side (workspace) and wrist frames through the existing same-origin camera proxy. Missing views use saved images. Replay and recording use only local images. The default simulated task uses observation sheets. The final-1 replay instead uses the time-lapse and wrist archive described below.

The room, table and people were adapted from demo/3d/src. The camera tips from a floor plan to the full room, then moves to the workbench. The room is positioned relative to the original arm frame. The rendered white shell is a visual treatment of the black arm in the camera images. Geist is bundled under GEIST-LICENSE.

The replay displays the run name. Live mode shows a shortened task ID, then the session ID when Codex reports one. Hover to see the full ID. Live activity labels summarize SSE output and do not confirm physical movement or completion.

## Voice

The server reads OPENAI_API_KEY from its environment or the project root .env. Text works without a key. POST /api/realtime/session first issues a one-use local token valid for 60 seconds. Posting the token and browser SDP to the same endpoint exchanges the offer for an expiring [GPT Live WebRTC connection ticket](https://developers.openai.com/api/docs/guides/voice-webrtc?api=live). The OpenAI project key stays on the server. Microphone use can incur API charges.

## Recording

With Playwright installed, Chrome available and Homebrew ffmpeg on PATH at /opt/homebrew/bin/ffmpeg, run `node record.cjs /path/to/empty/output/directory` against the running site. Each MP4 contains 1,593 frames at 30 fps. Output includes the full page at 1920×1080, the clean canvas at 1080×1080 and the browser window at both 1080×1080 and 960×1080. The two browser exports use the sim-browser-replay-v3 prefix. Pass an optional third argument of `browser`, `full` or `canvas` to record a single layout.

Open http://127.0.0.1:8796/frame.html?replay=final-1&fps=30 to review the browser version. The intro shows the recorded task title and run totals. The replay disables command and voice input. Recording never opens a microphone or launches Codex, and no synthetic thread ID is displayed.

## Replay data

Run `uv run --with pillow python build-replay.py` on macOS with the original .arm-local archive to regenerate assets/replay/timeline.json and cams/. Keep original file mtimes. The 1,413 sorted iPhone frames define the clock. For each one, the closest of 1,403 workspace images and 123 obs-*/002.jpg wrist images supply the other views. Nearest observations can precede or follow a frame. The displayed UTC time belongs to the latest Astra message. The word reveal is a presentation effect. The three user messages remain visible through their respective replies.

Job counts use achieved.sampled_at, including the limited salute recorded under error.record. Unsampled intermediate steps are spaced between move file creation (mtime) and the job's last sample. Pose lines show requested coordinates and yaw, followed by goal status and final joint error. Contact counts include the failed orange lift. Release counts follow the reconstruction's placement events. Elapsed spans the full camera interval (23:25). The end card uses the supplied duration through withdrawal (20:46) and fault count. Job 122 stopped limited and is shown as such.

## Replay timing and limits

- Video frames 0–119 contain the intro. Frame 120 maps to time-lapse image 1, and frame 1532 maps to image 1413. The final 60 frames hold the completed view.
- The arm uses RUA’s robot-soft-gripper-camera URDF and visual STLs. The renderer drives its joints from the indexed degree samples in assets/replay/final-1.json. The source interpolates measured endpoints. Timing for unsampled motion, grasps and releases is approximate. The start pose and final salute use job 1 and job 122 records where missing.
- Pieces follow the gripper frame in transit. Table and stack heights use 15.7 mm per layer, with horizontal positions from the run. The green-before-blue third floor, orange retry and changes to loose pieces follow the overhead footage. The loose pieces before manual staging are estimates. This is a reconstruction, not continuous motion capture or a physics solver.

Three.js, STLLoader, RoomEnvironment and RoundedBoxGeometry are local copies from jsDelivr three@0.160.0 with local imports. The painted wood shader was adapted from the v2 placement scene.
