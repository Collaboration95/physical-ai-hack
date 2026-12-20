"""Offline 3-D counterfactual study. No connection or move export to any real arm.
Cheap mode: collision boxes with a known initial fall. Arm mode: full MJCF contact.
Run via python lanes.py. Dimensions are representative assumptions in SI.
"""

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import csv
import itertools
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import mujoco as mj
import numpy as np

ROOT = Path(__file__).resolve().parent
DT = 0.0015
N = 7


def simple():
    blocks = "".join(
        f'<body name="B0_{j}"><freejoint/><geom name="b0_{j}" type="box" size=".0075 .0125 .0375" mass=".016" friction=".4 .001 .0001" condim="3" solref=".003 1"/></body>'
        for j in range(N)
    )
    return mj.MjModel.from_xml_string(
        f'<mujoco><option timestep="{DT}" impratio="10" integrator="implicitfast" cone="elliptic" iterations="10" ls_iterations="20"/><worldbody><geom name="table" type="plane" size="1 1 .02" friction=".4 .001 .0001" condim="3" solref=".003 1"/>{blocks}</worldbody></mujoco>'
    )


@lru_cache(None)
def model(full):
    if full:
        from pilot import addworld

        return addworld([-0.055, 0.055], [0.22 + 0.055 * j for j in range(N)], dt=DT)
    return simple()


@lru_cache(None)
def controls(side):
    from pilot import moves, plan

    return np.array(list(moves(plan([-0.055, 0.055][side]), DT)))


def run(spec):
    trial, mm, missing, full, noise = spec
    rng = np.random.default_rng(47621 + trial)
    m = model(full)
    count = 2 if full else 1
    side = int(trial % 2) if full else 0
    d = mj.MjData(m)
    if full:
        seq = controls(side)
        d.qpos[:6] = seq[0]
    mu = rng.uniform(0.25, 0.65)
    m.geom("table").friction[0] = mu
    shift = rng.uniform(-noise, noise, size=2) * 0.001
    front = np.array([0.2588353, 0]) if full else np.array([0.0, 0.0])
    for i in range(count):
        y = [-0.055, 0.055][i] if full else 0.0
        for j in range(N):
            b = m.body(f"B{i}_{j}")
            q = m.jnt_qposadr[b.jntadr[0]]
            g = m.geom(f"b{i}_{j}")
            g.friction[0] = rng.uniform(0.25, 0.5)
            # Move the absent bridge to a remote spot on the same plane.
            vacant = j == 5 and (missing if i == side else not missing)
            xy = (
                front
                + np.array([mm * j * 0.001, y])
                + shift
                + rng.uniform(-noise, noise, size=2) * 0.001
            )
            if vacant:
                xy = np.array([-0.6, y])
            angle = np.radians(rng.uniform(-5, 5))
            d.qpos[q : q + 7] = [
                *xy,
                0.03755,
                np.cos(angle / 2),
                0,
                0,
                np.sin(angle / 2),
            ]
            if j == 0 and not full:
                # Start 21 degrees past vertical, the lower front edge still on the floor.
                a = np.radians(21.0)
                d.qpos[q] += 0.0075 * (1 - np.cos(a)) + 0.0375 * np.sin(a)
                d.qpos[q + 2] = 0.0375 * np.cos(a) + 0.0075 * np.sin(a) + 0.00001
                d.qpos[q + 3 : q + 7] = [np.cos(a / 2), 0, np.sin(a / 2), 0]
                w = rng.uniform(0.5, 4)
                v = m.jnt_dofadr[b.jntadr[0]]
                d.qvel[v : v + 6] = [
                    d.qpos[q + 2] * w,
                    0,
                    (0.0075 * np.cos(a) - 0.0375 * np.sin(a)) * w,
                    0,
                    w,
                    0,
                ]
    if full:
        # Position actuator targets only. No prediction of RUA planner, calibration or protective stops.
        for u in seq:
            d.ctrl[:] = u
            mj.mj_step(m, d)
    else:
        mj.mj_step(m, d, nstep=round(1.65 / DT))
    down = d.xmat[-N * count :, 8].reshape(count, N) < np.cos(np.radians(40))
    other = down[1 - side].sum() if full else 0
    seen = down[side]
    goal = np.arange(N) < (5 if missing else 7)
    return dict(
        trial=trial,
        sim="arm" if full else "block",
        spacing_mm=mm,
        bridge="out" if missing else "in",
        noise_mm=noise,
        table_mu=round(mu, 3),
        side=side,
        count=int(seen.sum()),
        protected_fell=int(seen[-1]),
        neighbor_falls=int(other),
        exact=int(np.array_equal(goal, seen) and other == 0),
    )


def summary(rows):
    print("mode  spacing  bridge  ±jitter   exact / trials  red_falls  neighbor_falls")
    key = lambda x: (x["sim"], int(x["spacing_mm"]), x["bridge"], int(x["noise_mm"]))
    for k, rs in itertools.groupby(sorted(rows, key=key), key):
        group = list(rs)
        print(
            *k,
            sum(int(x["exact"]) for x in group),
            "/",
            len(group),
            sum(int(x["protected_fell"]) for x in group),
            sum(int(x["neighbor_falls"]) for x in group),
        )


def batch(specs, filename):
    t = time.monotonic()
    with ProcessPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(run, specs, chunksize=6))
    with open(ROOT / filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("Seconds:", round(time.monotonic() - t, 2))
    summary(rows)


if __name__ == "__main__":
    if "arm" in sys.argv:
        batch(
            [
                (10000 + i, mm, out, True, noise)
                for noise in [3, 7]
                for mm in [int(sys.argv[2])]
                for out in [0, 1]
                for i in range(30)
            ],
            "arm.csv",
        )
    else:
        batch(
            [
                (i, mm, out, False, 3)
                for mm in [35, 40, 45, 50, 55, 60, 65, 70, 75, 80]
                for out in [0, 1]
                for i in range(100)
            ],
            "lanes.csv",
        )
