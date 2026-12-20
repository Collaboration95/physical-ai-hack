"""Offline-only grasp experiments, SI units. No camera coordinates or robot commands."""

import os

import csv
import itertools
import sys
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import xml.etree.ElementTree as ET

# Limit each worker to one BLAS thread before loading native libraries.
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"

import mujoco as mj  # noqa: E402
import numpy as np  # noqa: E402
from scipy.interpolate import CubicSpline  # noqa: E402
from kinematics import XML, pose  # noqa: E402

DT = 0.002
# Nominal width, length, height (mm), mass (g). These are hypotheses.
objects = {
    "flat key": (18, 52, 2, 10),
    "tag": (30, 35, 8, 13),
    "red cube": (20, 20, 20, 12),
    "block": (31, 35, 16, 20),
    "key bundle": (20, 20, 20, 45),
    "tape rim": (8, 0, 45, 95),
}


@lru_cache(None)
def model(name, mass):
    tree = ET.parse(XML)
    tree.find("compiler").set("meshdir", str(XML.parent))
    tree.find("option").attrib.update(timestep=str(DT), iterations="35")
    world = tree.find("worldbody")
    for g in world.iter("geom"):
        if g.get("mesh") in ("fixed_finger", "moving_finger"):
            g.attrib.update(
                priority="1", condim="4", friction="0.85 .002 .0001", solref=".006 1"
            )
    ET.SubElement(
        world,
        "geom",
        name="table",
        type="plane",
        size="1 1 .02",
        friction=".5 .001 .0001",
    )
    b = ET.SubElement(world, "body", name="object")
    ET.SubElement(b, "freejoint")
    w, length, h, grams = objects[name]
    grams = mass or grams

    def box(x, y, z, w, length, h, m, a=0):
        def vec(*v):
            return " ".join(str(t / 1000) for t in v)

        ET.SubElement(
            b,
            "geom",
            type="box",
            pos=vec(x, y, z),
            size=vec(w / 2, length / 2, h / 2),
            mass=str(m / 1000),
            euler=f"0 0 {a}",
            solref=".006 1",
        )

    if name == "tape rim":
        for a in np.arange(20) * np.pi / 10:
            box(42 * np.cos(a), 42 * np.sin(a), 0, w, 13.4, h, grams / 20, a)
    elif name == "key bundle":
        box(0, 0, 0, w, length, h, 12)
        box(0, 33, -8, 16, 46, 4, 33)  # rigid attached blade, not a flexible chain
    else:
        box(0, 0, 0, w, length, h, grams)
    return mj.MjModel.from_xml_string(ET.tostring(tree.getroot(), encoding="unicode"))


@lru_cache(None)
def approach(radius, z, wait):
    refs = []
    for height in np.linspace(z + 55, z, 10):
        q, e, n, p = pose(radius / 1000, height / 1000, 90)
        if e > 0.0001 or n:
            raise ValueError((radius, height, e, n))
        refs.append(q)
    down = CubicSpline(np.linspace(0, 1, 10), refs)(
        0.5 - 0.5 * np.cos(np.linspace(0, np.pi, 350))
    )
    down[:, 5] = 0.68
    close = np.tile(down[-1], (250, 1))
    close[:, 5] = np.linspace(0.68, 0, 250)
    up = down[::-1].copy()
    up[:, 5] = 0
    return np.vstack(
        [
            down,
            close,
            np.tile(close[-1], (round(wait / DT), 1)),
            up,
            np.tile(up[-1], (160, 1)),
        ]
    ), p.copy()


def trial(t):
    name, r, z, mu, dx, dy, cap, wait, mass = t
    m = model(name, mass)
    m.geom_friction[m.geom_priority == 1, 0] = mu
    m.actuator_forcerange[5] = [-cap, cap]
    d = mj.MjData(m)
    seq, p = approach(r, z, wait)
    w, length, h, grams = objects[name]
    d.qpos[:6] = seq[0]
    d.qpos[6:9] = [
        p[0] + (0.5 * w - 3 + dx + (42 if name == "tape rim" else 0)) / 1000,
        p[1] + dy / 1000,
        h / 2000 + 0.0001,
    ]
    mj.mj_forward(m, d)
    last = seq[0]
    peak = 0
    touches = 0
    hold = []
    table = m.geom("table").id
    kp = m.actuator_gainprm[:, 0]
    kd = -m.actuator_biasprm[:, 2]
    for i, q in enumerate(seq):
        d.ctrl[:] = q + (d.qfrc_bias[:6] + kd * (q - last) / DT) / kp
        d.ctrl[5] = q[5]
        last = q
        mj.mj_step(m, d)
        peak = max(peak, abs(d.actuator_force[1]))
        if d.ncon:
            pair = d.contact.geom
            if np.any((pair == table).any(axis=1) & (pair < table).any(axis=1)):
                touches += 1
        if i >= len(seq) - 160:
            hold.append(d.qpos[8] * 1000 - h / 2)
    return (
        *t,
        round(min(hold), 2),
        round(peak, 3),
        touches,
        int(min(hold) > 30 and not touches),
    )


if __name__ == "__main__":
    weights = len(sys.argv) > 3 and sys.argv[3] == "weights"
    cases = list(
        itertools.product(
            ["red cube"] if weights else objects,
            [145, 195],
            [5, 9, 13],
            [0.45, 0.9],
            [-5, 0, 5],
            [-4, 4],
            [0.15, 0.294],
            [float(sys.argv[2])],
            [12, 30, 60, 100, 150, 200] if weights else [0],
        )
    )
    with ProcessPoolExecutor(max_workers=int(sys.argv[1])) as pool:
        out = csv.writer(sys.stdout)
        out.writerow(
            "object reach_mm tip_mm friction x_mm y_mm grip_cap_Nm wait_s mass_override_g held_mm peak_shoulder_Nm table_steps clean_lift".split()
        )
        for row in pool.map(trial, cases, chunksize=6):
            out.writerow(row)
