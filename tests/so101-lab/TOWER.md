# Can the arm actually play a tower turn?

**A full turn is possible in this simulation under favorable conditions. I would not depend on it for finals.** No block is welded to the fingers, teleported during the run or held in place by a constraint. The earlier domino numbers belong to a different experiment and do not answer this question.

Open [the replay](tower.html) offline. Drag to rotate, choose the full arm, play, scrub, or jump to Pull and Release. The viewer draws simplified arm links and sampled block poses. Physics uses mesh collisions. It shows one selected turn under five configurations, including failures. It does not select loose pieces or play an entire game.

## Mechanical idea

54 freely moving boxes alternate directions in 18 layers. The center block in layer 17 has only one layer above it and the correct orientation for the first position in layer 19. Flush jaws have no purchase. A simulated 15 g rigid hook with a 280 mm beam reaches over, pushes from the back, then rotates out of the way with a half-turn of the wrist. The normal jaw action pinches the protruding sides, pulls clear, lifts, advances, releases and retreats. The alternative gives the block a manual 27 mm head start and omits the hook.

In the successful nominal hook replay, the push moved the target 26.84 mm, the far end cleared the original tower face by 14.07 mm, peak displacement of any other center was 1.40 mm and final horizontal error was 1.25 mm. In the equal-thickness replay the target lands on top but another piece moved more than 76 mm. That is a failed turn.

| Condition | Equal target | Target 0.2 mm thinner |
|---|---:|---:|
| Direct pinch, flush start, both jaws combined | 0/8 | 0/8 |
| Manual 27 mm start, soft-jaw geometry | 0/18 | 12/18 |
| Rear hook, soft-jaw geometry | 0/18 | 12/18 |
| Rear hook, stock-jaw geometry | 0/18 | 0/18 |

[All raw runs](tower_trials.csv) are a deterministic sensitivity grid. Trial counts do not estimate real-world odds. The 108 started and hook trials vary lateral and vertical alignment by −1, 0 and +1 mm and block friction between 0.25 and 0.45. The stock comparison uses its own lateral offset and jaw command. The direct test tries four nominal approach depths, 0, 1, 3 and 5 mm. Thirteen additional simulations check timestep and gripper friction. Halving the nominal 2 ms step preserved the two nominal hook outcomes. The six loose-target soft-hook failures all came at one lateral offset. A millimeter mattered.

A pass requires full geometric clearance before lifting, transport above the stack, a settled landing in contact with the top layer after retreat, at most 5 mm horizontal error and 8 degrees orientation error, and no other block center moving over 5 mm or rotating over 8 degrees in sampled checks. These are engineering thresholds chosen for this experiment. The final target center must be within 2 mm of 277.5 mm height. See [the checks](tower.py).

## Assumptions and limitations

Blocks are nominally 75 × 25 × 15 mm, 16 g, 0.2 mm lateral gaps. The loose target has a 14.8 mm collision thickness with unchanged nominal inertia. The retail set was unavailable for measurements. Nominally flat, rigid bodies, a rigid hook mount, estimated friction and position control with gravity and velocity feedforward favor repeatability. Even the soft fingers are rigid collision geometry. Stock geometry is substituted from the matching URDF with the controller reference retained. The real arm, flex, camera, cable clearance, calibration, latency and attachment feasibility are unknown. This is a scripted physical feasibility experiment, with fixed target and poses. It is not an RL result or a proof of impossibility for any different method.

If curious, try holding a loose block by its end away from the tower, keeping it level and placing it on a stack. Only try a hand-started turn after repeated level transfers. Disclose the assist. The long rotating attachment is a simulation idea and would need independent mechanical and clearance testing.

## Reproduction

The [asset pin](assets.toml) targets [Hebbian's SO-101 repository](https://github.com/Hebbian-Robotics/so101/tree/cebc667f5c8df182d08f248ce0760b8e4e2e71a0/setup/assets/robot/so101). The archive excludes all model files. Read the upstream notices before redistributing any assets. The optional soft-gripper files have separate license considerations. Commands run from the extracted directory in Python 3.12. The HTML and PDF need no installation.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python fetch.py
python tower.py
python tower_trials.py
python tower_replay.py
python tower_build.py
python curling.py
python pitch_build.py
python field_kit.py
```

The build scripts check the recorded nominal outcomes and votes. Different numerical platforms may give different contacts on close calls. Keep the CSVs for comparison.
