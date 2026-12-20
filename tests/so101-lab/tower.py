"""Offline SO-101 block tower experiment. All 54 blocks are free rigid bodies."""

import xml.etree.ElementTree as ET
from functools import lru_cache

import mujoco as mj
import numpy as np
from scipy.interpolate import CubicSpline

from kinematics import XML, axis, pose

K = 49  # zero based index of layer 17's center
DT = 0.002
FRONT = 320.0
Z = 247.5
Y = 6.55
ROLL = 92.79


def vec(*xs):
    return " ".join(str(x * 0.001) for x in xs)


def use_stock(tree):
    from scipy.spatial.transform import Rotation

    # Keep the controller's reference coordinates fixed. Swap collision bodies and inertia.
    stock = ET.parse(XML.parent / "robot.urdf")
    for item in ["wrist_camera_mount_link", "wrist_camera_board_link"]:
        elem = tree.find(f'.//body[@name="{item}"]')
        if elem is not None:
            tree.find('.//body[@name="gripper_link"]').remove(elem)
    contacts = tree.find("contact")
    for e in contacts.findall("exclude"):
        if e.get("body2", "").startswith("wrist_camera"):
            contacts.remove(e)
    for name in ["gripper_link", "moving_jaw_so101_v1_link"]:
        b = tree.find(f'.//body[@name="{name}"]')
        for geom in b.findall("geom"):
            b.remove(geom)
        link = stock.find(f'./link[@name="{name}"]')
        inertia = b.find("inertial")
        src = link.find("inertial")
        inertia.attrib.clear()
        inertia.set("pos", src.find("origin").get("xyz"))
        inertia.set("mass", src.find("mass").get("value"))
        inertia.set(
            "fullinertia",
            " ".join(
                src.find("inertia").get(i)
                for i in ("ixx", "iyy", "izz", "ixy", "ixz", "iyz")
            ),
        )
        for g in link.findall("collision"):
            mesh = g.find("geometry/mesh").get("filename")
            mname = mesh[:-4]
            if tree.find(f'./asset/mesh[@name="{mname}"]') is None:
                ET.SubElement(
                    tree.find("asset"), "mesh", name=mname, file=str(XML.parent / mesh)
                )
            origin = g.find("origin")
            quat = Rotation.from_euler(
                "xyz", list(map(float, origin.get("rpy").split()))
            ).as_quat(scalar_first=True)
            ET.SubElement(
                b,
                "geom",
                type="mesh",
                mesh=mname,
                pos=origin.get("xyz"),
                quat=" ".join(map(str, quat)),
            )


def add_hook(tree):
    # A rigid cantilever on the wrist. Dimensions given in the gripper's pushing orientation.
    base = tree.find('.//body[@name="gripper_link"]')
    link = ET.SubElement(base, "body", name="hook")
    for name, x, z, l, h, mass in [
        ("foot", -82, -25, 12, 12, 2),
        ("beam", 55, -31, 280, 6, 9),
        ("back", 195, -48, 6, 40, 2),
        ("nose", 175, -65, 40, 6, 2),
    ]:
        ET.SubElement(
            link,
            "geom",
            name=name,
            type="box",
            size=vec(4, h / 2, l / 2),
            pos=vec(-6.778, z + 0.848, -106.683 - x),
            mass=str(0.001 * mass),
            friction=".4 .001 .0001",
            condim="3",
            solref=".006 1",
        )
    ET.SubElement(tree.find("contact"), "exclude", body1="hook", body2="gripper_link")


@lru_cache(None)
def build(dt=DT, hook=False, stock=False):
    tree = ET.parse(XML)
    tree.find("compiler").set("meshdir", str(XML.parent))
    tree.find("option").attrib.update(timestep=str(dt), iterations="45", impratio="5")
    if stock:
        use_stock(tree)
    if hook:
        add_hook(tree)
    body = tree.find("worldbody")
    for g in body.iter("geom"):
        if g.get("mesh") in (
            "moving_finger",
            "fixed_finger",
            "wrist_roll_follower_so101_v1",
            "moving_jaw_so101_v1",
        ):
            g.attrib.update(
                priority="1",
                condim="4",
                friction="1 .005 .0001",
                solref=".006 1",
                solimp=".95 .99 .001",
            )
    opts = {
        "friction": ".35 .001 .0001",
        "condim": "3",
        "solref": ".006 1",
        "solimp": ".97 .97 .0005",
    }
    ET.SubElement(body, "geom", name="table", type="plane", size="1 1 .02", **opts)
    for i in range(54):
        level = i // 3
        s = (i % 3 - 1) * 25.2
        x = 1000 * axis[0] + FRONT + 37.5 + (s if level % 2 else 0)
        y = Y + (0 if level % 2 else s)
        z = 7.5 + level * 15
        b = ET.SubElement(
            body,
            "body",
            name=f"B{i}",
            pos=vec(x, y, z),
            euler="0 0 1.5707963267948966" if level % 2 else "0 0 0",
        )
        ET.SubElement(b, "freejoint")
        ET.SubElement(
            b,
            "geom",
            name=f"g{i}",
            type="box",
            size=".0375 .0125 .0075",
            mass=".016",
            **opts,
        )
    return mj.MjModel.from_xml_string(ET.tostring(tree.getroot(), encoding="unicode"))


@lru_cache(None)
def solve(x, z):
    q, e, n, _p = pose(0.001 * x, 0.001 * z, 0, roll=ROLL)
    assert e < 0.0001 and n == 0, (x, z, q, e, n)
    return q[:5]


@lru_cache(None)
def motion(offset, depth, close, lift, drop, dt, zh, hook, dz, pull):
    near = FRONT - offset + depth
    clear = FRONT - 90 + depth
    start = near - 25
    high = 277.5 + lift
    end = FRONT + depth
    z = Z + zh
    steps = [
        ("Settle", 0.35, start, z, 0.34),
        ("Approach", 0.5, near, z, 0.34),
        ("Pinch", 0.35, near, z, close),
        ("Pull", pull, clear, z + dz, close),
        ("Pause", 0.16, clear, z + dz, close),
        ("Lift", 0.72, clear, high, close),
        ("Traverse", 1, end, high, close),
        ("Lower", 0.48, end, 277.5 + drop, close),
        ("Release", 0.33, end, 277.5 + drop, 0.34),
        ("Retreat", 0.6, end - 50, 277.5 + drop, 0.34),
        ("Observe", 0.5, end - 50, 277.5 + drop, 0.34),
    ]
    steps = [(*r, ROLL) for r in steps]
    if hook:
        reach = FRONT + 75 - 155
        above = Z + 65 + 36
        down = Z + 65
        a = ROLL - 180
        steps = [
            ("Settle", 0.35, reach + 10, above, 0.34, a),
            ("Reach behind", 0.65, reach + 10, down, 0.34, a),
            ("Push", 0.95, reach - offset, down, 0.34, a),
            ("Unhook", 0.82, reach + 10, down, 0.34, a),
            ("Raise", 0.65, reach + 10, above, 0.34, a),
            ("Roll", 2.1, reach + 10, above, 0.34, ROLL),
            ("Align", 1.25, start, z, 0.34, ROLL),
        ] + steps[1:]
    groups = []
    last = steps[0][2:]
    for phase, t, *target in steps:
        p = np.linspace(last, target, 9)
        refs = np.array(
            [np.r_[solve(x, z)[:4], np.radians(roll), j] for x, z, j, roll in p]
        )
        u = np.linspace(0, 1, round(t / dt) + 1)[1:]
        q = CubicSpline(np.linspace(0, 1, 9), refs)(0.5 - 0.5 * np.cos(np.pi * u))
        groups.append((phase, q))
        last = target
    return groups


def run(
    offset=27.0,
    depth=13.0,
    close=0.195,
    lift=25.0,
    drop=6.0,
    dy=0.0,
    zh=0.0,
    mu=0.35,
    pad=1.0,
    twist=0.005,
    dt=DT,
    gap=0.2,
    hook=True,
    dz=0.0,
    pull=1.3,
    stock=False,
    record=None,
    dx=0.0,
):
    m = build(dt, hook, stock)
    start = m.geom("g0").id
    m.geom_friction[start:, 0] = mu
    m.geom_friction[m.geom_priority == 1, :2] = pad, twist
    # Vary collision thickness while holding mass and inertia fixed.
    m.geom_size[start + K, 2] = 0.0075 - 0.0005 * gap
    d = mj.MjData(m)
    groups = motion(offset, depth, close, lift, drop, dt, zh, hook, dz, pull)
    d.qpos[:6] = groups[0][1][0]
    bodies = d.qpos[6:].reshape(54, 7)
    if not hook:
        bodies[K, 0] -= 0.001 * offset
    bodies[:, 1] += 0.001 * dy
    bodies[:, 0] += 0.001 * dx
    initial = bodies.copy()
    kp = m.actuator_gainprm[:, 0]
    kv = -m.actuator_biasprm[:, 2]
    mj.mj_forward(m, d)
    last = d.qpos[:6].copy()
    other = np.arange(54) != K
    drift = 0.0
    peak_angle = 0.0
    tick = 0
    n = 0
    for phase, qs in groups:
        for q in qs:
            d.ctrl[:] = q + (d.qfrc_bias[:6] + kv * ((q - last) / dt)) / kp
            last = q
            mj.mj_step(m, d)
            tick += 1
            if tick % 5 == 0:
                displacement = (
                    np.linalg.norm(bodies[other, :3] - initial[other, :3], axis=1).max()
                    * 1000
                )
                drift = max(drift, displacement)
                dot = abs((bodies[other, 3:] * initial[other, 3:]).sum(1)).min()
                peak_angle = max(peak_angle, np.degrees(2 * np.arccos(min(1.0, dot))))
            if record is not None and (tick == 1 or tick % round(0.05 / dt) == 0):
                record(m, d, phase, drift)
        if phase == "Push":
            n = (initial[K, 0] - bodies[K, 0]) * 1000
        if phase == "Pause":
            r = np.empty(9)
            mj.mju_quat2Mat(r, bodies[K, 3:])
            margin = 1000 * (
                axis[0]
                + (FRONT + dx - 0.2) * 0.001
                - bodies[K, 0]
                - abs(r[:3]) @ m.geom_size[start + K]
            )
            clean = (
                drift <= 5
                and peak_angle <= 8
                and margin > 0
                and abs(bodies[K, 2] - 0.2475) < 0.012
            )
        if phase == "Traverse":
            raised = bodies[K, 2] > 0.28 and abs(bodies[K, 0] - initial[52, 0]) < 0.015
    if record is not None:
        record(m, d, phase, drift)
    if (
        abs(tick * dt - d.time) > dt * 0.01
        or not np.isfinite(d.qpos).all()
        or max(d.warning.number) > 0
    ):
        raise RuntimeError("Numerical warning or reset")
    err = np.linalg.norm((bodies[K, :2] - initial[52, :2]) * 1000)
    angle = np.degrees(2 * np.arccos(min(1.0, abs(bodies[K, 3]))))
    resting = (
        abs(bodies[K, 2] * 1000 - 277.5) < 2.0
        and np.linalg.norm(d.qvel[6 + 6 * K : 9 + 6 * K]) < 0.01
    )
    pairs = d.contact.geom
    mask = np.any(pairs == start + K, axis=1)
    partners = pairs[mask]
    supported = bool(
        np.any((partners >= start + 51) & (partners <= start + 53))
    ) and not np.any(partners < start)
    ok = (
        clean
        and raised
        and drift <= 5
        and peak_angle <= 8
        and err <= 5
        and angle <= 8
        and resting
        and supported
    )
    return {
        "pass_turn": int(ok),
        "clean_pull": int(clean),
        "push_mm": round(n, 2),
        "clearance_mm": round(margin, 2),
        "peak_other_mm": round(float(drift), 2),
        "peak_other_deg": round(float(peak_angle), 2),
        "final_xy_mm": round(float(err), 2),
        "final_z_mm": round(float(bodies[K, 2] * 1e3), 2),
        "final_deg": round(float(angle), 2),
        "supported": int(supported),
    }


if __name__ == "__main__":
    print(run())
