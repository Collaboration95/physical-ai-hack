# SO-101 bench test · 20 December

## Physical arm

The wrist camera showed the empty jaws open. RUA returned an opening of −13.09% before power, then 3.58% after the first 4% command. Negative opening puts the resting jaw past the configured zero. The next three commands to 8.5% measured 8.079%, 8.079%, 8.079%. Returning to 4% from above measured 4.500%, 4.397%, 4.397%. All seven jobs completed. The five arm angles remained unchanged at the sampled endpoints to 0.01°. These are motor readings, not measurements of jaw gap or grip force. No object was grasped. The two approaches to 4% gave different readings. Check the jaw endpoints and approach direction before precision work.

## Simulation

From tests/so101-lab using Python with the lab requirements installed, run each line separately. Eight low-priority workers leave compute available for the cameras.

```sh
nice -n 12 python bench_pick.py 8 0 > pick-results/wait-0.csv
nice -n 12 python bench_pick.py 8 4.5 > pick-results/wait-4.5.csv
nice -n 12 python bench_pick.py 8 4.5 weights > pick-results/weights.csv
```

The local MuJoCo model starts above one object, descends for 0.7 s, commands jaw closure over 0.5 s, waits 0 or 4.5 simulated seconds, then lifts 55 mm in 0.7 s. A clean lift requires the object center to stay more than 30 mm above its starting height throughout the final 0.32 s, with no robot contact with the table during the trial. Each group crosses two reaches, three fingertip heights, two friction coefficients, six placement errors and two jaw torque caps. These deterministic grid counts do not estimate real-world probability.

Each CSV has 864 rows. The weight sweep repeats the 12 g cube as a control. Across all three datasets there are 2,448 distinct cases. A zero mass override uses the nominal mass from bench_pick.py. The short wait scored 0/864. In a representative trace the fingers were still closing during ascent. Adding a wait scored 344/864. This is a model timing sensitivity, not a suggested real robot delay.

The gripper is rigid in simulation. Objects use approximate dimensions, invented masses, idealized geometry and no neighbors. The key bundle is a rigid cube and blade without chain motion. No approach from the real resting pose, camera alignment, cable, human, physical motor temperature or real load test is modeled. Peak shoulder torque is simulated. Some failures reach the simulated actuator limit. Do not infer safe payload or send these poses directly to the robot.

For a first real pick, use an isolated lightweight rectangular block. The key ring can snag. Raise the tabletop camera to keep the entire base, both fingertips and the working area in view. Use diffuse light and a known rectangle for scale, then register the table to the robot frame and verify with a noncontact hover before descending.
