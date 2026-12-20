# Can GPT-6.3 Astra watch video of the arm? (SIMULATION ONLY)

All results are from the MuJoCo sim (`RUA_API_URL=http://127.0.0.1:8892`, `RUA_CONNECTION=sim`), 20 Dec. No real arm, no 8792, no serial port. "Sim" timings are sim job time plus real API latency. Nothing here is measured physical motion.

## Verdict
**Yes, video works, but only in the client-side form, and it is slow and token-heavy for a control loop.** The model understands motion over time from a clip. Inside the RUA agent (which uses function tools) the hosted/Files-API form is rejected, so the app has to answer the model's `video_read` calls itself. Each video turn costs about +10 s and about 2.5x the input tokens. For the real arm: keep stills as the default; use video only as an optional "verify what just happened" step after a risky or ambiguous move.

## 1. Request shapes (confirmed against the docs and live calls)
Docs: `tools-video-understanding.md`. Only `gpt-6.3-astra` supports it.

**Hosted (server) read, works standalone.** Upload mp4 with Files API `purpose=user_data`, then:
```json
{"model":"gpt-6.3-astra",
 "tools":[{"type":"video_read","execution":"server"}],
 "input":[{"role":"user","content":[
   {"type":"input_video_reference","execution":"server","file_id":"file-..."},
   {"type":"input_text","text":"..."}]}]}
```
Live call (3.5 s mp4 built from 6 `sim_overview` job frames, 76 KB, upload 1.2 s): response in 20 s, **3302 input / 406 output tokens**. Output items: `video_metadata_call`, `video_read_call` (4 fps, 400x300), a second `video_read_call` (10 fps, 320x240 for 3.3-3.5 s), then the answer. The description was correct over time: arm folded near the block for 0-0.8 s, lifts, holds, unfolds up and to the right 1.8-2.3 s, moves slightly down and stops above the block from 2.6 s. So it does track motion over time.

**Hosted cannot be mixed with function tools.** Adding `{"type":"video_read","execution":"server"}` next to the agent's function tools returns `400 Hosted video preview cannot be combined with tools that require a client handoff.` The RUA agent is all function tools, so this path is unusable there.

**Client (app) read, what the agent uses.** Tool `{"type":"video_read","execution":"client"}`; reference `{"type":"input_video_reference","execution":"client","video_id":"<id>"}` in a user message. The model then emits (in order, per video):
1. `video_metadata_call` (`call_id`, `video_id`) -> reply `{"type":"video_metadata_call_output","execution":"client","call_id","output":{"duration_seconds","width","height","source_fps","has_audio":false}}`
2. `video_read_call` (`start_seconds`, `end_seconds`, `frames:{fps,size}`, `modalities:["frames"]`, `compression:0.05`) -> reply `{"type":"video_read_call_output","execution":"client","call_id","status":"completed","output":{"frames":[{"timestamp_seconds":t,"image_url":"data:image/jpeg;base64,..."}]}}`

Replies go in the next request (`previous_response_id` chain, `store:true`, as the agent already does). No encoder needed: the job's sampled JPEGs are served directly on the job clock. In sim runs the model asked for fps 1, 320x240, whole clip; we return our real sampled frames in range (no resizing).

## 2. Code change (reference agent, opt-in `RUA_AGENT_VIDEO=1`)
Directory `.venv/src/rua/examples/typescript/agent/src/` (in the `.venv` checkout, not tracked by this repo; full diff saved as `hack/video-astra.patch`, about 175 lines added):
- `video.ts` (new, 90 lines): `videoEnabled()`, `jobClips(history)` (one clip per camera from `robot.jobImages()`), `answerVideoCall()` (serves metadata and read calls from the frames; ranges with no sample get the last earlier frame).
- `loop.ts` (+10): after each batch with a `run_job`, if enabled, `conversation.addVideos(jobClips(environment.robot.jobImages()))`.
- `providers/types.ts` (+12): `VideoClip`, optional `ModelConversation.addVideos`.
- `providers/openai.ts` (+65): `addVideos` queues a user message ("Use the video_read tool to watch this video..." + `input_video_reference`); adds the client `video_read` tool once clips exist; `nextTurn` now loops internally: it answers video calls, re-requests, and sums usage into one turn. If video calls arrive together with function calls the answers ride along with the next function outputs. It logs `video: model made N client video call(s)` to stderr.
- Typecheck clean; agent unit tests 60/60 pass. Off by default, so existing runs are unchanged.

Gotcha: without telling the model to call `video_read`, it ignored the attached references (3 runs, zero video calls). The label text must say to use the tool.

## 3. Sim runs
Task (same for all): move the gripper about 100 mm above the block at x=220, yaw 85, lower to about 40 mm, finish; speed <= 40 deg/s. Cameras `sim_overview,sim_wrist`. All five runs succeeded (final z 40.0 mm in the sim, block untouched per the model's own report). Wall time is from process start; "model calls" counts what the agent counts (video reads inside a turn are not counted as calls, but their tokens are in the totals).

| Run | Wall | Model calls | Input (cached) | Output |
|---|---|---|---|---|
| gpt-6.3-astra, standard, no video | 28.1 s | 5 | 32,354 (17,933) | 538 |
| gpt-6.3-astra, **fast**, no video | 23.6 s | 5 | 29,700 (16,021) | 472 |
| gpt-6.2-astra, **ultrafast**, no video | 21.1 s | 5 | 31,087 (16,952) | 483 |
| gpt-6.3-astra, standard, **video** | 51.6 s | 5 | 79,527 (50,354) | 1,014 |
| gpt-6.3-astra, fast, **video** | 42.2 s | 5 | 80,448 (51,030) | 1,031 |

(Earlier standard runs where video was attached but the model never read it: 28-37 s, about 32k input, as the baseline. Single runs, so expect a few seconds of noise.)

Video reads in the standard video run: after each `run_job` the model made 2 `video_metadata_call`s (one per camera), then 2 `video_read_call`s (fps 1, 320x240, `start 0` to the clip end of 1.35-2.0 s), then continued. That is about 3 API requests per video turn instead of 1.

**Cost and time per video turn** (from run totals; no per-turn usage is printed):
- Extra input is about +24k tokens per video turn (+47k over 2 video turns), mostly cached re-reads of the growing context across the 3 internal requests; the uncached extra is only about 5k per turn. Output roughly doubles (+250 tokens per turn).
- Extra latency about 9-12 s per video turn (gap between consecutive `run_job` log lines: 5-6 s without video, 14-18 s with video in the standard run; about 15 s in the fast run).
- The standalone hosted call was 20 s for one 3.5 s clip.

Did the model use it? Yes: it requested metadata and reads for both cameras after every `run_job` once told to. Its final text said "camera views showed a gap between the fingers and the block, with no visible contact", but the stills it also receives would give the same answer on this slow, simple move, so this task does not show video improving the outcome. We did not test a case where stills are ambiguous (for example a grasp that slips).

## 4. Recommendation for the real arm
- **Keep stills as the default loop.** Video made the same simple task 1.8x slower and about 2.5x more input for no better result here. `--inference-mode fast` on 6.3-astra gives about 16% off; `gpt-6.2-astra --inference-mode ultrafast` about 25% off, at similar token counts.
- **Use video only for verification** of one risky move (a grasp, a lift, a contact), via `RUA_AGENT_VIDEO=1` or by turning it on for a single job. Pair it with `--inference-mode fast`.
- **Real-camera caveats:** job images are sparse and irregular (about 2 frames per second in total, alternating cameras; 8 frames for a 3 s job), so the "video" is a slideshow with timestamps. The wrist camera got only 2-3 frames per job. If the arm is fast or the grasp is brief, ask for a higher sample rate or keep a separate recording. Real-arm cameras may be larger JPEGs than the sim's, so frame size and tokens could go up; add a resize step before enabling it.
- Job frames stay on the server for at most 5 minutes, and the agent reads them right after the job, so this is safe.
- Not done: a test on the real arm (off limits), a test of the hosted file path inside the agent (rejected by the API), and persistent-reasoning mode (ignored).

Logs: scratchpad `run_*.log` files; patch: `hack/video-astra.patch`.
