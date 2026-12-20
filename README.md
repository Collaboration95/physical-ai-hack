<p align="center">
  <a href="https://htmlpreview.github.io/?https://github.com/Collaboration95/physical-ai-hack/blob/main/docs/slides.html">
    <img src="docs/art/hill-climb.gif" width="100%" alt="A swarm of stars turns into the OpenAI knot, then the SO-101 arm and the Hill Climb summit logo.">
  </a>
</p>

# Jibnip · Robot Cleanup by Hill Climb

**[Open the interactive slides](https://htmlpreview.github.io/?https://github.com/Collaboration95/physical-ai-hack/blob/main/docs/slides.html)** · [Watch the 31-second demo](https://htmlpreview.github.io/?https://github.com/Collaboration95/physical-ai-hack/blob/main/docs/slides.html#demo) · [Download the HTML deck](https://raw.githubusercontent.com/Collaboration95/physical-ai-hack/main/docs/slides.html)

Press **Space** to start, **← →** to navigate, **F** for fullscreen and **M** for sound.

**Who sets up Jenga after everyone walks away?** We built Jibnip, a robot that takes the scattered blocks and builds the next tower. On our final run, one SO-101 arm placed **11 blocks in 12 grasps**. Five pairs, then a single green block on top.

| Before · 00:17 | After the arm withdrew · 00:35 |
| --- | --- |
| ![Eleven scattered blocks on the table](docs/art/start.jpg) | ![Five pairs and a centered green cap](docs/art/tower.jpg) |

[3D replay](#replay-the-run) · [Astra controller brief](hack/RUA-AGENT.md) · [Physical run log](hack/RUA-RUNS.md) · [MuJoCo experiments](tests/so101-lab/)

## We asked Astra for advice. It suggested dominoes.

Our early scripts could report a completed move with a finger resting on top of a block. We showed the failures to GPT-6.3 Astra. Its [recommendation](hack/EVAL-ASTRA.md) was to spend the remaining time knocking down five dominoes.

With help from Hebbian Robotics, we recalibrated the arm and put **GPT-6.3 Astra in the control loop**. We kept the Jenga blocks.

## How Astra and Hebbian RUA work together

1. **Observe.** An overhead iPhone locates loose pieces. A side webcam shows tower height. A wrist camera shows whether the block sits squarely between the fingers.
2. **Decide.** GPT-6.3 Astra runs in Codex with our [controller instructions](hack/RUA-AGENT.md). It reads fresh images and joint feedback, chooses the next short action and writes a motion job. The earlier Python scripts are experiments.
3. **Move.** [Hebbian’s RUA SDK and CLI](https://github.com/Hebbian-Robotics/rua) connect the agent to the SO-101. RUA executes the requested poses, gripper commands and speed limits, then returns measured joint positions, gripper opening and job status.
4. **Check.** Astra inspects the new scene before continuing. After a release, it checks that the block stayed put as the fingers withdrew.

We used **Hebbian Cloud RUA** for the second robot sequence in the film. The black-arm tower run documented here used Hebbian’s RUA server locally over USB. The white 3D arm in the interface visualizes the run using recorded joint feedback.

![Our second robot stacking blocks with Cloud RUA, captured from the demo at 00:39](docs/art/cloud-rua.jpg)

## Why one extra grasp?

On the fourth level the gripper reported 9.4°. That looked normal. The wrist camera showed the orange block tipping. Astra set it down on clear table space and picked it up closer to the middle. The second reading was almost identical, but this time the block lay flat beside yellow.

| First grip · 9.4° | Second grip · 9.3° |
| --- | --- |
| ![The orange block tips in the jaws](docs/art/tilt.jpg) | ![The same block held flat after the retry](docs/art/regrip.jpg) |

The run took **120 jobs and 20 minutes 47 seconds** across two sessions, including the gap. The team rerouted a cable, moved loose pieces between jobs and asked for extra floors. The arm made all eleven tower placements. These figures describe one physical run.

## Replay the run

With Node.js 22.12 or newer, run the following from the repository root.

```sh
cd demo-site
JIBNIP_LIVE=0 node server.mjs
```

Open [the recorded 3D replay](http://127.0.0.1:8796/frame.html?replay=final-1&fps=30) or the [interactive demo](http://127.0.0.1:8796/). Playback needs no robot or API key. See [the demo guide](demo-site/README.md) for camera timing and how the replay was built.

## Explore the build

- [Run analysis](hack/RUN-ANALYSIS.md) and [motion diagnosis](hack/MOTION-DIAGNOSIS.md) explain the missed grasps, cable snags and changes to the agent brief.
- [MuJoCo lab](tests/so101-lab/) contains the model, simulations and benchmark results. Simulation numbers are separate from hardware measurements.
- [Bench notes](docs/arm.md), [dashboard](robot.html) and [hardware tools](tools/) document the physical setup. Hardware profiles and calibration stay private. The recorded poses are specific to our table and arm.
- [Demo source](demo-site/) includes the Three.js room, arm and camera replay. [Hill Climb](demo/hillclimb/) is the animated team end card.

<p align="center">
  <img src="docs/art/hill-climb.jpg" width="360" alt="Team Hill Climb">
</p>

Built by **Hill Climb** at the OpenAI × Hebbian Robotics Physical AI Hackathon.
