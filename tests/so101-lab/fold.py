"""Simplified fold test. Rigid pre-creased flap with a hinge and backstop, no paper deformation."""

import csv
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from xml.etree import ElementTree as ET

import mujoco as mj
import numpy as np

from kinematics import ROOT, XML, axis, pose
from pilot import moves

DT = 0.0015


@lru_cache(None)
def flap_model():
    tree = ET.parse(XML)
    tree.find("compiler").set("meshdir", str(XML.parent))
    tree.find("option").set("timestep", str(DT))
    world = tree.find("worldbody")
    ET.SubElement(
        world, "geom", name="table", type="plane", size="1 1 .01", solref=".004 1"
    )
    flap = ET.SubElement(world, "body", name="flap", pos=f"{axis[0] + 0.211} 0 .002")
    ET.SubElement(
        flap,
        "joint",
        name="crease",
        type="hinge",
        axis="0 1 0",
        range="-.25 1.56",
        damping=".00002",
        stiffness=".0001",
        solreflimit=".003 1",
    )
    ET.SubElement(
        flap,
        "geom",
        type="box",
        name="paper",
        pos="0 0 .0375",
        size=".0007 .045 .0375",
        mass=".00054",
        solref=".003 1",
    )
    return mj.MjModel.from_xml_string(ET.tostring(tree.getroot(), encoding="unicode"))


@lru_cache(None)
def commands():
    steps = []
    for x, z, p, t in [
        (0.133, 0.106, 68, 0.45),
        (0.14, 0.045, 75, 1),
        (0.22, 0.039, 76, 1.28),
        (0.264, 0.019, 75, 0.96),
        (0.264, 0.103, 62, 1.12),
        (0.15, 0.105, 68, 1.5),
    ]:
        q, err, n, _ = pose(x, z, p)
        assert err < 0.0001 and not n, (x, z, err, n)
        steps.append((q, t))
    return np.array(list(moves(steps, DT)))


def episode(spec, record=False):
    strength, seed = spec
    m = flap_model()
    d = mj.MjData(m)
    r = np.random.default_rng(140000 + seed)
    start = -np.radians(r.uniform(10, 28))
    m.jnt_range[-1, 0] = start
    m.qpos_spring[-1] = start
    # Relative to gravity at horizontal. At the end of a 1-radian rotation
    # the hinge torque is 'strength' times the peak gravitational torque.
    m.jnt_stiffness[-1] = strength * 0.00054 * 9.81 * 0.0375
    m.body("flap").pos[0] = axis[0] + 0.211 + r.uniform(-0.006, 0.006)
    m.geom("paper").friction[0] = r.uniform(0.25, 0.8)
    seq = commands()
    d.qpos[:6] = seq[0]
    d.qpos[-1] = start
    frames = []

    def snapshot():
        frames.append(
            [
                round(1000 * d.time),
                round(10000 * d.qpos[-1]),
                *[
                    round(x * 1000, 1)
                    for xyz in np.vstack((d.xanchor[:5], d.site_xpos[0]))
                    for x in [xyz[0], xyz[2]]
                ],
            ]
        )

    peak = -4
    min_z = 1.0
    surface = False
    hit = False
    for i, u in enumerate(seq):
        d.ctrl[:] = u
        mj.mj_step(m, d)
        peak = max(peak, d.qpos[-1])
        min_z = min(min_z, d.site_xpos[0, 2])
        if record and i % 22 == 0:
            snapshot()
        if i % 6 == 0:
            for c in d.contact:
                colliders = [m.geom(geom).name for geom in c.geom]
                if "table" in colliders and "paper" not in colliders:
                    surface = True
                if "paper" in colliders and "table" not in colliders:
                    hit = True
    if record:
        for i in range(32):
            mj.mj_step(m, d, nstep=22)
            snapshot()
        return [round(1000 * m.body("flap").pos[0], 1), frames]
    mj.mj_step(m, d, nstep=700)
    return dict(
        strength=strength,
        seed=seed,
        hit=int(hit),
        min_tip_z_mm=round(min_z * 1000, 1),
        arm_table=int(surface),
        peak_deg=round(np.degrees(peak), 1),
        end_deg=round(np.degrees(d.qpos[-1]), 1),
        passed_vertical=int(peak > 0),
        closed=int(d.qpos[-1] > np.radians(75) and not surface),
    )


if __name__ == "__main__":
    levels = (0.05, 0.25, 0.45, 0.65, 1.0)
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(
            pool.map(episode, [(k, i) for k in levels for i in range(40)], chunksize=10)
        )
    with open(ROOT / "fold.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for k in levels:
        group = [r for r in rows if r["strength"] == k]
        print(
            k,
            {
                key: sum(r[key] for r in group)
                for key in ["hit", "passed_vertical", "closed", "arm_table"]
            },
            "example",
            group[0],
        )
