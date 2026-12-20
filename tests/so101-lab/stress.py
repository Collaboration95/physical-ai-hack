"""Compare the same joint commands with alternate gripper geometry, sizes and spacings.
Uses Hebbian's pinned stock URDF gripper geometry in their simulation arm as a sensitivity check.
No use of hardware, physical predictions need measured calibration and real runs.
"""

import csv
import itertools
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree as ET

import mujoco as mj
from scipy.spatial.transform import Rotation

from learn import ROOT, episode, model


@lru_cache(None)
def alternate(height, grip):
    from kinematics import XML

    soft = model(height)
    if grip == "soft":
        return soft
    # Same arm and drive model. Replace just the two gripper links from the stock URDF.
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "soft.xml"
        # Obtain the matching XML in this process. mj_saveLastXML uses the last loaded model.
        model.cache_clear()
        soft = model(height)
        mj.mj_saveLastXML(str(file), soft)
        tree = ET.parse(file)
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
    pos = stock.find('./joint[@name="gripper_frame_joint"]/origin').get("xyz")
    for el in (
        tree.find('.//site[@name="gripper_frame"]'),
        tree.find('.//body[@name="gripper_frame_link"]'),
    ):
        if el is not None:
            el.set("pos", pos)
    return mj.MjModel.from_xml_string(ET.tostring(tree.getroot(), encoding="unicode"))


def sample(spec):
    height, space, grip, s = spec
    m = alternate(height, grip)
    out = episode(5, 3, 96000 + 1000 * height + s, rig=(m, height, 90, space))
    return dict(height=height, space=space, grip=grip, **out)


def report(rows):
    for grip in ["soft", "stock"]:
        print(grip, "/ each 100 trials per cell")
        print("Height / pitch", 45, 50, 55, 60, 65)
        for h in [45, 50, 55, 60, 65, 75]:
            print(
                h,
                *[
                    sum(
                        1
                        for row in rows
                        if row["grip"] == grip
                        and int(row["height"]) == h
                        and int(row["space"]) == s
                        and int(row["reward"]) == 1
                    )
                    for s in [45, 50, 55, 60, 65]
                ],
            )


if __name__ == "__main__":
    if "check" in sys.argv:
        for h in [45, 55, 75]:
            for grip in ["stock", "soft"]:
                print(sample((h, 55, grip, 0)))
    else:
        t = time.monotonic()
        specs = itertools.product(
            [45, 50, 55, 60, 65, 75],
            [45, 50, 55, 60, 65],
            ["soft", "stock"],
            range(100),
        )
        with ProcessPoolExecutor(max_workers=5) as pool:
            rows = list(pool.map(sample, specs, chunksize=50))
        with open(ROOT / "stress.csv", "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0]))
            wr.writeheader()
            wr.writerows(rows)
        print("seconds", round(time.monotonic() - t, 2))
        report(rows)
