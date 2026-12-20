"""Offline one-step bandit using a full SO-101 MJCF. Never operates hardware.
Reward +1 for removing just the specified link and stopping only that row,
-1 otherwise. Fit and evaluate tables separately. Only learned Q-values, no neural net.
"""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import mujoco as mj
import numpy as np

ROOT = Path(__file__).resolve().parent
# Representative dimensions and offset from the centre line in mm. Vary both independently.
CONTEXTS = [(h, y) for h in [55, 65, 75] for y in [60, 90]]
ACTIONS = [(h, y) for h in [30, 45, 60, 75] for y in [80, 110]]


@lru_cache(None)
def model(height):
    import xml.etree.ElementTree as ET

    from pilot import addworld

    m = addworld(
        [-0.075, 0.075], [0.175 + 0.055 * (j - 2) for j in range(7)], dt=0.0015
    )
    if height == 75:
        return m
    # Scale the blocks before compiling, including their inertia and collision geometry.
    import tempfile

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "base.xml"
        mj.mj_saveLastXML(str(path), m)
        tree = ET.parse(path)
        for geom in tree.iter("geom"):
            if geom.get("name", "").startswith(("b0_", "b1_")):
                s = height / 75
                geom.set("size", f"{0.0075 * s} {0.0125 * s} {0.0375 * s}")
                geom.set("mass", str(0.016 * s**3))
        return mj.MjModel.from_xml_string(
            ET.tostring(tree.getroot(), encoding="unicode")
        )


def episode(ctx, action, seed, noise=4, record=False, rig=None, bias_mm=0):
    from shield import traj

    h, width = CONTEXTS[ctx]
    height, extension = ACTIONS[action]
    side = seed % 2
    if rig is None:
        m = model(h)
        spacing = 55
    else:
        m, h, width, spacing = rig
    rng = np.random.default_rng(seed)
    d = mj.MjData(m)
    mu = rng.uniform(0.25, 0.65)
    m.geom("table").friction[0] = mu
    starts = []
    shift = rng.uniform(-noise, noise, 2) * 0.001
    for i in range(2):
        for j in range(7):
            b = m.body(f"B{i}_{j}")
            q = m.jnt_qposadr[b.jntadr[0]]
            m.geom(f"b{i}_{j}").friction[0] = rng.uniform(0.25, 0.5)
            d.qpos[q] += ((j - 2) * (spacing - 55) + bias_mm) * 0.001
            d.qpos[q + 1] = (2 * i - 1) * width * 0.001
            d.qpos[q : q + 2] += shift + rng.uniform(-noise, noise, 2) * 0.001
            d.qpos[q + 2] = h * 0.0005 + 0.00005
            angle = np.radians(rng.uniform(-5, 5))
            d.qpos[q + 3 : q + 7] = [np.cos(angle / 2), 0, 0, np.sin(angle / 2)]
            if j == 0:
                starts.append((q, m.jnt_dofadr[b.jntadr[0]]))
    seq = traj(height * 0.001, 87, 0, extension * 0.001, 2 * side - 1)
    d.qpos[:6] = seq[0]
    frames = []

    def snapshot():
        # Cartesian block centres + rotation matrices, tool tip and joint anchors, millimetres.
        blocks = np.column_stack((d.xpos[-14:] * 1000, d.xmat[-14:]))
        arm = np.vstack((d.xanchor[:5], d.site_xpos[0])) * 1000
        frames.append(
            dict(
                t=round(d.time, 3), b=blocks.round(4).tolist(), a=arm.round(2).tolist()
            )
        )

    for k, u in enumerate(seq):
        d.ctrl[:] = u
        mj.mj_step(m, d)
        if record and k % 24 == 0:
            snapshot()
    before = (d.xmat[-14:, 8].reshape(2, 7) < np.cos(np.radians(40))).copy()
    # A separate release, equivalent to tipping the first of each manually, after the arm returns.
    for q, v in starts:
        a = np.radians(21)
        half = 0.0005 * h
        thick = half * 0.2
        d.qpos[q] += thick * (1 - np.cos(a)) + half * np.sin(a)
        d.qpos[q + 2] = half * np.cos(a) + thick * np.sin(a) + 0.00001
        d.qpos[q + 3 : q + 7] = [np.cos(a / 2), 0, np.sin(a / 2), 0]
        w = rng.uniform(0.5, 4)
        d.qvel[v : v + 6] = [
            d.qpos[q + 2] * w,
            0,
            (thick * np.cos(a) - half * np.sin(a)) * w,
            0,
            w,
            0,
        ]
    if record:
        for i in range(55):
            mj.mj_step(m, d, nstep=20)
            snapshot()
    else:
        mj.mj_step(m, d, nstep=1100)
    after = d.xmat[-14:, 8].reshape(2, 7) < np.cos(np.radians(40))
    goal = np.ones((2, 7), bool)
    goal[side, 3:] = False
    ok = before.sum() == 1 and before[side, 2] and np.array_equal(after, goal)
    row = dict(
        ctx=ctx,
        action=action,
        seed=seed,
        side=side,
        mu=round(mu, 3),
        before=int(before.sum()),
        saved_lane_falls=int(after[side].sum()),
        other_falls=int(after[1 - side].sum()),
        reward=1 if ok else -1,
    )
    if record:
        return row, frames
    return row


def task(spec):
    return episode(*spec)


def table(rows):
    q = np.zeros((len(CONTEXTS), len(ACTIONS)))
    n = np.zeros(q.shape, int)
    for row in rows:
        idx = (row["ctx"], row["action"])
        n[idx] += 1
        q[idx] += (row["reward"] - q[idx]) / n[idx]
    return q, n


def batch(specs, filename):
    start = time.monotonic()
    with ProcessPoolExecutor(max_workers=5) as pool:
        rows = list(pool.map(task, specs, chunksize=12))
    with open(ROOT / filename, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print("seconds", round(time.monotonic() - start, 2), len(rows), "trials")
    if filename == "training.csv":
        print(
            "Training rates by context x action",
            np.round(0.5 * (table(rows)[0] + 1), 3),
            flush=True,
        )
    return rows


def train():
    rows = batch(
        [
            (c, a, 12000 + c * 1000 + s)
            for c in range(6)
            for s in range(50)
            for a in range(8)
        ],
        "training.csv",
    )
    q, n = table(rows)
    (ROOT / "policy.json").write_text(
        json.dumps(
            dict(
                contexts=CONTEXTS,
                actions=ACTIONS,
                q=q.round(4).tolist(),
                counts=n.tolist(),
                best=q.argmax(axis=1).tolist(),
                global_best=int(q.mean(axis=0).argmax()),
            ),
            indent=2,
        )
    )


def evaluate():
    pol = json.loads((ROOT / "policy.json").read_text())
    # New seeds. One paired eval per layout and policy, deduplicate identical actions.
    kinds = ["random", "fixed_45_110", "best_fixed", "learned"]
    planned = []
    for ctx in range(6):
        for s in range(100):
            seed = 40000 + ctx * 1000 + s
            acts = [
                int(np.random.default_rng(seed + 643900).integers(len(ACTIONS))),
                3,
                pol["global_best"],
                pol["best"][ctx],
            ]
            planned.extend((ctx, a, seed) for a in set(acts))
    results = {
        (r["ctx"], r["action"], r["seed"]): r for r in batch(planned, "holdout.csv")
    }
    for i, k in enumerate(kinds):
        counts = []
        for ctx in range(6):
            correct = 0
            for s in range(100):
                seed = 40000 + ctx * 1000 + s
                a = [
                    int(np.random.default_rng(seed + 643900).integers(len(ACTIONS))),
                    3,
                    pol["global_best"],
                    pol["best"][ctx],
                ][i]
                correct += results[ctx, a, seed]["reward"] == 1
            counts.append(correct)
        print(k, counts, sum(counts), "/600", flush=True)


if __name__ == "__main__":
    if "sanity" in sys.argv:
        for c in range(6):
            print(episode(c, 3, 12224 + c))
    else:
        train()
        evaluate()
