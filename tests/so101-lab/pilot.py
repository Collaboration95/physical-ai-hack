"""SO-101 scene, exploratory forward push and joint interpolation."""

import mujoco as mj
import numpy as np

from kinematics import XML, axis, pose


def plan(y=0, hf=0.052, roll=0):
    states = []
    for x, h, p, t in [
        (0.174, 0.112, 62, 0.4),
        (0.181, hf, 68, 0.8),
        (0.242, hf, 68, 0.95),
        (0.181, hf, 68, 0.92),
        (0.174, 0.112, 62, 0.8),
    ]:
        q, err, n, pos = pose(np.hypot(x, y), h, p, np.degrees(np.arctan2(y, x)), roll)
        assert err < 0.0001 and not n, (q, err, n)
        states.append((q, t))
    return states


def addworld(ys, run, dt=0.001):
    import xml.etree.ElementTree as ET

    tree = ET.parse(XML)
    tree.find("compiler").set("meshdir", str(XML.parent))
    tree.find("option").set("timestep", str(dt))
    body = tree.find("worldbody")
    ET.SubElement(
        body,
        "geom",
        name="table",
        type="plane",
        size="1 1 .02",
        pos="0 0 0",
        friction=".45 .001 .0001",
        condim="3",
        solref=".003 1",
    )
    for i, y in enumerate(ys):
        for j, r in enumerate(run):
            b = ET.SubElement(
                body, "body", name=f"B{i}_{j}", pos=f"{axis[0] + r} {y} .0376"
            )
            ET.SubElement(b, "freejoint")
            ET.SubElement(
                b,
                "geom",
                name=f"b{i}_{j}",
                type="box",
                size=".0075 .0125 .0375",
                mass=".016",
                friction=".4 .001 .0001",
                condim="3",
                solref=".003 1",
            )
    return mj.MjModel.from_xml_string(ET.tostring(tree.getroot(), encoding="unicode"))


def moves(states, dt):
    prev = states[0][0]
    for q, t in states:
        for i in range(round(t / dt)):
            u = (i + 1) * dt / t
            yield prev + (q - prev) * (0.5 - 0.5 * np.cos(np.pi * u))
        prev = q
