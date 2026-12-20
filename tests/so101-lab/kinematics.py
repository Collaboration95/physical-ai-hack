"""Offline geometry tests only. The model's tool site is not a measured calibration."""

from pathlib import Path

import mujoco as mj
import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parent
XML = ROOT / "model/robot-soft-gripper-camera.xml"
m = mj.MjModel.from_xml_path(str(XML))
d = mj.MjData(m)
axis = m.body("shoulder_link").pos.copy()


def pose(radius, height, pitch, azimuth=0, roll=0):
    a = np.radians(azimuth)

    def residual(x):
        d.qpos[:] = [-a, *x, np.radians(roll), 0.0]
        mj.mj_kinematics(m, d)
        mj.mj_camlight(m, d)
        p = d.body("gripper_frame_link").xpos
        v = d.body("gripper_frame_link").xmat.reshape(3, 3)[:, 2]
        return np.array(
            [
                (p[0] - axis[0]) * np.cos(a) + (p[1] - axis[1]) * np.sin(a) - radius,
                p[2] - height,
                0.1
                * (
                    np.arctan2(-v[2], v[0] * np.cos(a) + v[1] * np.sin(a))
                    - np.radians(pitch)
                ),
            ]
        )

    res = least_squares(
        residual, [-0.6, 0.85, 1.1], bounds=m.jnt_range[1:4].T, gtol=1.0e-12
    )
    residual(res.x)
    mj.mj_forward(m, d)
    return d.qpos.copy(), np.max(np.abs(res.fun)), d.ncon, d.site_xpos[0].copy()


if __name__ == "__main__":
    for h in [0.05, 0.09, 0.115, 0.16]:
        for pitch in (45, 60, 70, 80, 90):
            print("height (mm)", h * 1e3, "pitch", pitch, "radii (mm)", end=" ")
            rads = []
            for r in np.arange(0.10, 0.45, 0.01):
                q, err, ncon, pos = pose(r, h, pitch)
                if err < 0.0001 and not ncon:
                    rads.append(int(round(r * 1000)))
            print((min(rads), max(rads)) if rads else None)
    for a in [-40, 0, 40]:
        for r in [0.18, 0.22, 0.24]:
            q, e, n, p = pose(r, 0.05, 65, a)
            print(a, r, q.round(3), e, n, p.round(3))
