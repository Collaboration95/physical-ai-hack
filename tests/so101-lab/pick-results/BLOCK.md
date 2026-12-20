# Rectangular block follow-up

Offline MuJoCo only. Run from pick-results with PYTHONPATH=.. and ../../../.venv/sim/bin/python -B on block.py, validate.py and render.py in sequence. The renderer records joint and free-body positions from bench_pick.trial and projects each geometry’s convex outline every tenth integration step.

All 960 trials use a 5 mm nominal tip height and 0.15 N·m jaw cap. Positive shift moves the simulated object along X, keeping the arm trajectory fixed. x_mm is shift_mm plus error_mm. A pass requires more than 30 mm center rise relative to nominal rest throughout the final 320 ms and zero reported robot–table steps.

block.csv crosses 145/195 mm reach, friction 0.45/0.9, X error −5/0/5 mm and Y ±4 mm at 20 g. With +3 mm shift the 1, 1.5, 2, 3 and 4.5 s waits yielded 0, 0, 10, 24 and 24 passes out of 24 each. At 3 s, minimum held rises ranged from 53.55 to 54.41 mm. Zero shift yielded 16/24 at both 3 and 4.5 s.

variation.csv uses 170/220 mm, friction 0.35/0.65, X error −6/−3/0/3/6 mm, Y ±6 mm and 15/25/40 g at 3 s. Zero, +2 and +3 mm scored 71, 64 and 81 out of 120 respectively. At +3 mm the two friction groups scored 29/60 and 52/60. Placement remains sensitive at either edge. The +2 mm condition was added after inspecting results. These are exploratory deterministic counts, with no physical calibration or hardware tests.

## Rotatable replay

From pick-results run `PYTHONPATH=.. ../../../.venv/sim/bin/python orbit.py` to rebuild orbit.html. It samples the same successful trial as render.py every 80 ms plus the final state. Reduced convex hulls are for display only. The 54.31 mm minimum is measured by the simulation at full resolution. Drag to orbit or press Show lift to skip the settling period.
