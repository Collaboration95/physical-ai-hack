# Jibnip gets one practice shot

**Choose Last Shot if the cap glides predictably. Choose Spoiler Arm if it sticks, veers or the controller cannot repeat a stroke.** Both use the same arm, a stationary camera, an A4 surface, cardboard, tape and visual reasoning. Bring a marker, a bottle cap and a dark card. A teammate can reset the cap. No shopping, trained policy or paid GPU is needed. Check the organizers' rules on pre-event work before reusing preparation code.

Open [the interactive 20-idea ballot](shortlist.html) and [print both test sheets](field-kit.pdf) at actual size, or draw them by hand. For the separate stacking experiment, [open the movable tower replay](tower.html).

## The first 20 minutes with a moving arm

1. Start with the organizer's setup. Check which gripper, camera, stop control and RUA motions are available. Secure the arm and get a clear area. Mark the paper and camera positions. Use a flat, light card paddle with permission. Rehearse a slow, unloaded pass and check clearance along the entire stroke. Never send this simulation's joint targets to the arm.
2. **Test the physical trick before adding a model.** Use one start mark, one cap and one speed. Shoot five short and five long strokes. Film from above. Measure the cap center. Make sure the cap keeps moving after the paddle retracts.
3. My go/no-go test is two separate landing bands, with each band narrower than the scoring zone. If the puck only gets pushed, try a smoother surface or a flatter cap once. Switch to the dark card by minute 20 if the distinction still isn't visible. Keep the original video.
4. For the fallback, teach three poses for a dark paper strip. View the sheet through the public camera and shuffle the answer row five times. Test full coverage at all three positions. Aim for five correct covers, no visible answers and a fast reset. Use fictional spoilers.

## The one-minute film

**0–7 seconds.** A human slides a cap toward a drawn target. Leave a colored mark on the replay. The title asks “Can it beat you with one practice shot?”

**7–20 seconds.** A judge chooses the surface and adds two simple landmarks beside the lane. Example instruction on a card reads “Land between the island and the shark, as close to the island as possible.” Show the robot’s chosen band before moving. Keep the target within the calibrated region. If that is too much for the first build, use a single target.

**20–34 seconds.** Practice shot. Show a real landing measurement. If it overshoots, give the robot a tiny backward glance at the cap. Put its one-line decision on screen, for example “11 mm long. Shortening the next stroke.” If it hits first time, keep the hit and defend it. Never fake a miss.

**34–49 seconds.** Same cap and surface, same start, one revised slide. Put both measured landing marks on the same overhead image. Show the human's best distance against the robot's actual distance. If the human wins, the arm bows.

**49–60 seconds.** Show an uncut movement with the cap traveling free of the paddle and one score across real resets. Include a miss if it illustrates the limit. In finals, let a judge draw a new target and take the human turn. Use an overhead view on the projector so centimeters look large.

## Four jobs for six hours

| Elapsed | Arm operator | Camera and measurements | OpenAI and RUA | Story and submission |
|---|---|---|---|---|
| First 20 min with arm | Test two strokes | Fix camera, ruler and lighting | Check tool access, one image request | Make both props and film the first tests |
| By hour 2 | Repeat one safe motion | Detect center before and after | Request the next bounded action | Save first working video and plan reset |
| Hours 2–4 | Test repeatability | Mark both landings | Interpret judge's drawing and verify outcome | Record ten rounds with real misses |
| Hour 5 | Freeze arm motion | Freeze overlay | Rehearse a refusal for unclear goals | Cut a minute, rehearse stage run |
| Hour 6 | Help with final take | Check video and evidence | Check repository setup | Check team bio, public YouTube, X, LinkedIn, repository and form |

The last hour is a submission buffer. The actual [event notes](../../hack/EVENT.md) list the required links and judging headings. Live finals allow three minutes plus questions.

## What actually makes the decision

- Give an OpenAI vision model the marked photo, judge's instruction and a numbered scale. Ask for a permissible interval, a preferred target and an uncertainty flag. Treat markings as scene data. If ambiguous, ask for a redraw. A second observation of the landed disk can change the next action.
- Use local image measurements for distances. Two points on the printed scale set a one-dimensional pixel conversion for a perpendicular, fixed view. Use four corners and rectify if the camera is angled. For an early test, click the cap center manually and disclose it.
- Expose small **team-defined** tools around the calibrated RUA motions. For example, use `observe_lane`, `propose_stroke`, `shoot` and `park`. These names describe your implementation. They are not promises about the SDK. Validate the motion range locally. Require a cleared lane and operator confirmation, and park before every manual reset.
- From two observed median landing distances D1 and D2 and local strokes L1 and L2, calculate gain = (L2 − L1) / (D2 − D1). If D2 is too close to D1, stop. Use linear interpolation for the first shot. For the second, add gain × (target − landing) to the first stroke, bounded by the tested stroke range. Keep speed fixed. Compare against simply repeating. This is one-step feedback. Training or changing language-model weights is unnecessary.
- If the table behaves repeatably, try swapping a paper lane for a smooth desk **between rounds**. Calibrate and choose targets in the overlapping range. The model may decline an unreachable request. Keep one surface for both shots of each round.
- Spoiler Arm uses the same observe, choose, execute and verify sequence. Read three handwritten lines in a private still. Choose the one revealing the ending. Move the card to that row. A new image must show the bar covering the text before projecting the redacted photo. The judge can substitute a new story or ask for the clue to be concealed instead. Use the strip only for entertainment.

## What the earlier footage actually shows

I sampled the organizer's [recap](https://x.com/ivanleomk/status/2130653795424374879), its linked demo videos and a separate drink demo. Awards refer to that previous event. I used these observations to guide the presentation. The clips reveal neither judging weights nor reliability rates.

| Project | Moment worth watching | What to borrow |
|---|---|---|
| [1 · Snackers](https://x.com/ivanleomk/status/2130653848637448703) | 0:00–0:04 starts at the plate. Around 0:34–0:40 the person bites the fry. | Show a physical result and a human reaction in the same shot. |
| [2 · RSI](https://x.com/ivanleomk/status/2130653910344061311) | 0:15–0:39 shows an intended star read as a pipe, a reported 1 mm pen change and actual stars on paper. | Keep evidence of both attempts. Verify on the real object. |
| [3 · BenchMate](https://x.com/ivanleomk/status/2130653966698676456) | 0:23–0:42 shows pausing, a part handoff and return to sorting. Later a person puts a board into the jaw. | Let a person change the task. Allow human setup. |
| [Mention · Object Scanner](https://www.youtube.com/watch?v=XcL4UsF8t3M&t=42s) | 0:42–0:55 moves from animation to sped-up hardware, a keychain and model comparison. | Pair the physical result with a prediction. Distinguish simulation and hardware. |
| [Mention · I Really Need a Drink](https://www.youtube.com/watch?v=oQvr4B_pOzw&t=20s) | 0:20–0:45 shows cups in fixed locations and two pours into a third cup. The clip does not establish measured volumes. | Constrain the work surface. Let the outcome carry the story. |

[The organizer named both mentions](https://x.com/ivanleomk/status/2130654021015023983). Edited footage and accelerated segments give no estimate of success per attempt.

## Evaluation and files

The four reviewers received [the same slate and footage notes](jury.md) and the published criteria. GPT-6.3 Astra emphasized visible learning, Opus 5.5 reliability, Fable 5.2 a one-minute film, and Gemini 4 Neon inventive simplicity. Each ranked ten of twenty. I gave 10 points down to 1 by rank, zero if omitted. Ties favor more ballots, then original ID. Open [the shortlist](shortlist.html) for the exact votes and subsequent simplifications. These are subjective model preferences. The four published criteria are innovation and creativity, reliability, X factor and style, with no stated weights.

[Curling notes](curling.md) cover 864 simulated shots, including 216 paired comparisons across three timing setups. [Tower notes](TOWER.md) cover 137 stacking tests. OpenAI and RUA integration is proposed. None of these files moves a real robot. No hardware, paid cloud jobs or live model credentials were used in the simulations.
