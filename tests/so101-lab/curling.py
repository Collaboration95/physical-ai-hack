"""Offline single-lane SO-101 shots. SI internally, output in mm."""

import csv
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mujoco as mj
import numpy as np

from kinematics import XML, axis, pose

START, END, PUCK = 0.120, 0.230, 0.180


def build(dt):
    tree = ET.parse(XML)
    tree.find("compiler").set("meshdir", str(XML.parent))
    tree.find("option").set("timestep", str(dt))
    world = tree.find("worldbody")
    frame = tree.find(".//body[@name='gripper_frame_link']")
    frame.remove(frame.find("inertial"))
    ET.SubElement(
        frame,
        "geom",
        name="blade",
        type="box",
        pos="0 0 .022",
        size=".0015 .03 .022",
        mass=".003",
        friction=".3 .001 .0001",
        solref=".003 1",
    )
    ET.SubElement(
        world,
        "geom",
        name="table",
        type="plane",
        size="1 1 .02",
        friction=".1 .001 .0001",
        solref=".003 1",
    )
    body = ET.SubElement(world, "body", name="disk")
    ET.SubElement(body, "freejoint")
    ET.SubElement(
        body,
        "geom",
        name="puck",
        type="cylinder",
        size=".016 .007",
        mass=".005",
        friction=".1 .001 .0001",
        solref=".003 1",
    )
    return mj.MjModel.from_xml_string(ET.tostring(tree.getroot(), encoding="unicode"))


def path():
    out = []
    for x in np.linspace(START, END, 23):
        q, err, n, _ = pose(x, 0.05, 90, roll=2.79)
        assert err < 1e-5 and not n
        out.append(q)
    return np.array(out)


Q = path()


def shot(m, hold, end, mu, dx=0, dy=0, v=0.25):
    stroke = end / 1000 - START
    dt = m.opt.timestep
    for name in ("table", "puck"):
        m.geom(name).friction[0] = mu
    d = mj.MjData(m)
    d.qpos[:6] = Q[0]
    d.ctrl[:] = Q[0]
    x0 = axis[0] + PUCK
    d.qpos[6:9] = [x0 + dx, dy, 0.00705]
    mj.mj_step(m, d, nstep=round(0.35 / dt))
    t = np.arange(0, stroke * (1 / v + 1 / 0.2) + 0.55, dt)
    # Optionally hold the last setpoint between controller samples.
    step = round(hold / dt)
    t = t[np.arange(len(t)) // step * step]
    r = np.minimum(t * v, stroke - 0.2 * (t - stroke / v))
    controls = np.array(
        [np.interp(r, np.linspace(0, END - START, len(Q)), q) for q in Q.T]
    ).T
    blade, puck = [m.geom(g).id for g in ("blade", "puck")]
    last = None
    peak = -1
    size = m.geom_size[blade]
    clearance = 10
    vmax = 0
    for u in controls:
        d.ctrl[:] = u
        mj.mj_step(m, d)
        peak = max(
            peak, d.geom_xpos[blade, 0] + np.abs(d.geom_xmat[blade, :3]) @ size + 0.016
        )
        clearance = min(
            clearance, d.geom_xpos[blade, 2] - np.abs(d.geom_xmat[blade, 6:]) @ size
        )
        vmax = max(vmax, np.abs(d.qvel[:6]).max())
        for c in d.contact:
            if blade in c.geom and puck in c.geom:
                last = d.geom_xpos[puck, 0]
    tail = d.qpos[6:8].copy()
    mj.mj_step(m, d, nstep=round(0.1 / dt))
    drift = np.linalg.norm(d.qpos[6:8] - tail) * 1000
    assert not np.any(d.warning.number)
    return {
        "drift_mm": drift,
        "mu": mu,
        "dx_mm": dx * 1000,
        "dy_mm": dy * 1000,
        "speed": v,
        "end_mm": end,
        "hit": int(last is not None),
        "land_mm": (d.qpos[6] - x0) * 1000,
        "coast_mm": (d.qpos[6] - last) * 1000 if last is not None else 0,
        "beyond_mm": (d.qpos[6] - peak) * 1000,
        "y_mm": d.qpos[7] * 1000,
        "clearance_mm": clearance * 1000,
        "rad_s": vmax,
    }


def group(spec):
    dt, mu, hold = spec
    m = build(dt)
    rng = np.random.default_rng(415)
    rows = []

    def add(kind, i, goal, *args):
        a = shot(m, hold, *args)
        rows.append(
            dict(dt=dt, hold=hold, surface=mu, kind=kind, trial=i, goal=goal, **a)
        )
        return a["land_mm"]

    def jitter():
        return (mu + rng.uniform(-0.01, 0.01), *rng.uniform(-0.002, 0.002, 2))

    for v in (0.15, 0.25, 0.35, 0.4, 0.45, 0.55):
        add("speed", 0, 0, 190, mu, 0, 0, v)
    for end in (185, 205, 225):
        for i in range(6):
            add("range", i, 0, end, *jitter())

    # Two endpoints on the middle surface suggest ~0.8 mm stroke per mm range.
    def clamp(x):
        return np.clip(x, 180, 230)

    for goal in (35, 55, 75):
        for i in range(8):
            end = clamp(205 + 0.8 * (goal - 48))
            first = add("first", i, goal, end, *jitter())
            seen = first + rng.uniform(-2, 2)
            reset = jitter()
            add("repeat", i, goal, end, *reset)
            add("adjust", i, goal, clamp(end + 0.8 * (goal - seen)), *reset)
    return rows


def report(group):
    print("dt, hold, friction", group[0]["dt"], group[0]["hold"], group[0]["surface"])
    print("max drift mm in final 0.1 s", round(max(r["drift_mm"] for r in group), 3))

    def values(kind, key="land_mm", end=None):
        return np.array(
            [
                r[key]
                for r in group
                if r["kind"] == kind and (end is None or r["end_mm"] == end)
            ]
        )

    print("speed sweep", values("speed").round(1))
    print("endpoint | landing | coast | beyond blade (mm, min / median / max)")
    for end in (185, 205, 225):
        print(
            end,
            *[
                np.percentile(values("range", key, end), [0, 50, 100]).round(1)
                for key in ("land_mm", "coast_mm", "beyond_mm")
            ],
        )
    print("repeat then adjust abs error (mean, median, worst)")
    for kind in ("repeat", "adjust"):
        err = np.abs(values(kind) - values(kind, "goal"))
        print(kind, np.array([err.mean(), np.median(err), err.max()]).round(2))
    print(
        "no contacts",
        sum(not r["hit"] for r in group),
        "minimum clearance",
        round(min(r["clearance_mm"] for r in group), 2),
    )


if __name__ == "__main__":
    specs = [
        (dt, mu, hold)
        for dt, hold in ((0.001, 0.001), (0.0005, 0.0005), (0.001, 0.04))
        for mu in (0.12, 0.25, 0.40)
    ]
    with ProcessPoolExecutor(max_workers=4) as pool:
        groups = list(pool.map(group, specs))
    with Path(__file__).with_suffix(".csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=groups[0][0].keys())
        writer.writeheader()
        for rows in groups:
            report(rows)
            writer.writerows(rows)
