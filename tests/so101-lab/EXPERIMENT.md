# What the simulation can tell us

**Use this to choose the first physical experiment.** No physical arm, real cameras, live API calls or RUA hardware jobs were tested. All physics ran locally on CPU. The replay shows a schematic arm following simulated joint anchors, with the actual simulated block poses. The paper view shows a hinged panel from the side.

## What was learned

Each round has one decision. Try one of eight sweeps, observe the final board and assign a reward of +1 for a clean rescue or −1 otherwise. For each combination of setup and action, the new action value is the previous mean plus the difference between reward and mean divided by the updated count. Pick the action with highest estimated value. This is a small, tabular, one-step decision problem with exhaustive simulation. No language-model weights or motor-controller network were trained.

The [OpenAI RL introduction](https://spinningup.openai.com/en/latest/spinningup/rl_intro.html) describes the more general problem of optimizing rewards across many steps. That extra machinery buys little when the robot must do exactly one thing. A useful LLM role is to translate an unseen goal into a desired board state, request a skill, then check images for physical success or a reason to stop.

- Training used six setups. Blocks had upright lengths of 55, 65 or 75 mm and rows were 120 or 180 mm apart. Each of the six setups used 50 random layouts, with eight actions on the same layout. That is 300 distinct training layouts and 2,400 training episodes.
- Actions were four heights and two lateral extents. The winning single variant used a virtual 45 mm tool target height and a 110 mm endpoint offset from the centerline. These refer to the simulator's coordinates. Teach new positions at the venue. Never copy the targets or joint angles onto hardware.
- Success requires only block 3 of the selected lane to tilt more than 40° before release. Then the first two blocks on that lane fall, the remaining four stay up and all seven of the other lane fall. The first block on each lane is tilted by a separate simulated event after withdrawal. Actual release timing was not tested.
- Test used 600 new layouts from the same six setup families, 100 each. Each policy faced exactly the same conditions. Identical actions shared the same rollout for each seed, giving 1,475 distinct test executions. The simulator knows the desired side. Vision and language errors are outside these numbers.
- A uniform random action scored **307/600**. One best action per setup scored **578/600**. Pooling the training trials and selecting a single best action scored **581/600**. A fixed 45/110 comparison is the same action as the pooled winner. Three extra successes are weak evidence of a difference. Choose the simpler policy because it needs fewer real calibrations. A person can also pick a sensible stroke. The comparison with random actions does not prove learning beats a skilled operator.
- A local Python run spent roughly 55 seconds on training and 34 on the paired holdout on this machine. No GPU is necessary for this scale. Use the Training tab to replay average updates on balanced batches of the measured trials.

## Geometry and transfer

The model source is [the SO-101 asset pin in Hebbian RUA](https://github.com/Hebbian-Robotics/rua/blob/main/robots/so101/assets.toml). This study uses [the pinned source revision](https://github.com/Hebbian-Robotics/so101/tree/cebc667f5c8df182d08f248ce0760b8e4e2e71a0/setup/assets/robot/so101). The primary arm is the soft-gripper camera model from the [RUA MuJoCo example](https://github.com/Hebbian-Robotics/rua/tree/main/examples/mujoco_sim). The alternate swaps in URDF stock jaw geometry and inertia and removes the optional camera. It reuses the drive model and original joint paths. Thus the alternate measures sensitivity to a jaw change without recalibration.

The SO-101 model has shoulder pan and lift, elbow flex, wrist flex and roll, and a gripper. Nominal arm joint limits in this asset are approximately ±110°, ±100°, ±96.8°, ±95° and −157° to +163°. Configured limits and calibration on the actual unit take precedence. Some positions work only at a slanted approach. In the virtual arm, both targets at 90 mm to either side of the centerline were reachable.

The baseline 75 mm block is a 75 × 25 × 15 mm rectangular prism of 16 g. Other dimensions scale uniformly and mass scales with volume. These are design assumptions, not retailer measurements. The block and table friction inputs vary over 0.25–0.50 and 0.25–0.65. MuJoCo combines contact parameters for each pair. A whole-board translation and per-piece offsets each vary up to ±4 mm per axis, with individual yaw up to ±5°. The two starts receive slightly varying angular speeds. Variation models a small set of errors. It does not sample every plausible material, pose, motor or release behavior.

- **Size study.** 6,000 additional episodes varied length, center spacing and gripper geometry. Each combination has 100 trials. The interactive Block sizes tab shows all 60 cells. Sizes around 65–75 mm and 55 mm spacing were forgiving. The soft and stock models scored 100 and 98 at 65 mm, and 100 and 100 at 75 mm. The same spacing with a 45 mm block scored zero in both. Short blocks also require lower contact and more clearance in reality.
- **Placement study.** 900 more episodes introduced directional shifts along the rows, on 75 mm blocks and 55 mm spacing. At −20 mm, the models scored 18/50 and 10/50. At +20 mm, they scored 46/50 and 50/50. This direction dependence is a warning about path geometry. It is not an accuracy specification for the SO-101.
- **Total for sideways rescue.** 2,400 + 1,475 + 6,000 + 900 = **10,775 simulated arm episodes**. Several actions share layouts by design. Experiments are distinct and should not be pooled to claim a single success percentage.
- **Separate fallback test.** A coarse scan of 2,000 rows started the first block by itself. With one missing piece, 40 mm spacing allowed the final block to fall 96 times out of 100. At 55 mm it never did. In an additional 120 arm simulations at 55 mm, a forward trigger produced the expected pattern for both complete and gapped rows. This easier trigger is a backup. The sideways task and the forward trigger have separate results.

### Why a traditional tower is a different challenge

For a nominal 25 × 15 mm center opening, we tested whether both closed fingers together could follow a block straight into the space it left. At a 10 mm insertion, sweeping roll in 0.1° increments, the best rectangular envelope still exceeded that opening for both modeled grippers. This check uses rigid collision hulls. It does not exclude nudging with one finger, using a narrower tool, pulling a protruding piece, compression of real soft fingers or playing a short cooperative round. No full tower extraction was simulated.

### What is missing

The experiment uses position actuators, numerical inverse kinematics and smooth joint interpolation in MuJoCo. It bypasses the RUA server and uses a 1.5 ms physics step. It does not reproduce a particular calibrated arm, the full controller, serial latency, the profile delay, firmware safety stops, camera blind spots, a bumped table, exact edge bevels, or elastic finger pads. A physically present operator must independently check all clearances and remain in control. The charts are simulation results only.

## Small origami experiment

The [IROS report](https://aarvis.github.io/robotic-origami-iros2026/#reading-paths) describes a bimanual system trained on demonstrations, with cameras and tactile features. DUM-E reports first place with 50/100 and three of five stages reached. One experimental estimator could appear to advance while the robot moved without the paper. The finalist omitted that estimator. The practical insight here is to look at the object after release.

We represented one already formed crease with a rigid 75 × 90 mm panel, a backstop, gravity and a torsional spring. We tested five assumed stiffnesses, 40 trials each, varying initial angle, hinge position and contact friction. All 200 sweeps crossed vertical. The three softer settings stayed within 15° of closed after release in 120/120 trials. The two stiffer settings did so in 0/80. The two examples in the replay share a start and sweep. The hinge settings have not been measured on any actual paper. The model cannot learn or create a permanent crease, simulate a sheet buckling, or show that the arm can pick a corner off a flat table.

## Reproducing the study

Open the single HTML file offline for all results. To check the saved scores or rerun physics, work in this directory using Python 3.12 and uv. The zip excludes downloaded meshes and the virtual environment. The model fetch requests only public files at the pinned revision. It checks the assets with published checksums. Review the upstream license and optional gripper notice before redistribution.

```sh
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
python verify.py
python fetch.py
python verify.py --physics
```

The optional physics check replays six cases from each of seven CSVs. Exact physics may vary across platforms. The full study overwrites results in its directory. Make a copy first if keeping both.

```sh
python lanes.py
python lanes.py arm 55
python learn.py
python stress.py
python alignment.py
python fit.py
python fold.py
python replay_data.py
python pack.py
python mat.py
```

The replay includes four illustrative held-out runs with seeds 45015 and 45008. A short sweep fails and the selected longer sweep succeeds in each pair. These examples were picked to illustrate a failure mode. The aggregate chart uses all 600 test layouts. The Training tab reorders the trials by sweep index so each slider increment adds a balanced batch. The paper tab uses the same initial seed for each of two hinge conditions.
