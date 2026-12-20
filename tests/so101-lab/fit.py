"""Geometric check of finger profiles next to a tight layer, no tower dynamics.
For several depths behind the closed tip, find the smallest rectangular window
around both fingers. Compare with the end of a block.
A feasible box fit would be necessary but insufficient to pull a piece free.
"""

import mujoco as mj
import numpy as np

from stress import alternate


def profile(kind, depth):
    m = alternate(75, kind)
    d = mj.MjData(m)
    mj.mj_forward(m, d)
    # At joint zero the approach is +x, roll is around x. Collect gripper collision vertices.
    from scipy.spatial import ConvexHull

    sets = []
    for i in range(m.ngeom):
        if m.body(m.geom_bodyid[i]).name not in [
            "gripper_link",
            "moving_jaw_so101_v1_link",
        ]:
            continue
        g = m.mesh(m.geom_dataid[i])
        start = g.vertadr[0]
        pts = m.mesh_vert[start : start + g.vertnum[0]]
        sets.append(pts @ d.geom_xmat[i].reshape(3, 3).T + d.geom_xpos[i])
    all_pts = np.vstack(sets) * 1000
    cut = all_pts[:, 0].max() - depth
    slices = [all_pts[all_pts[:, 0] >= cut, 1:]]
    for mesh in sets:
        points = mesh * 1000
        if points[:, 0].max() < cut:
            continue
        triangles = ConvexHull(points).simplices
        a = points[triangles.ravel()]
        b = points[np.roll(triangles, 1, axis=1).ravel()]
        crossed = ((a[:, 0] < cut) & (b[:, 0] > cut)) | (
            (a[:, 0] > cut) & (b[:, 0] < cut)
        )
        a, b = a[crossed], b[crossed]
        f = (cut - a[:, 0]) / (b[:, 0] - a[:, 0])
        slices.append(a[:, 1:] + (b[:, 1:] - a[:, 1:]) * f[:, None])
    yz = np.vstack(slices)
    yz = yz[ConvexHull(yz).vertices]
    bounds = []
    for k in range(1800):
        a = np.radians(k / 10)
        rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        bounds.append(np.ptp(yz @ rot, axis=0))
    return np.array(bounds)


if __name__ == "__main__":
    for kind in ["stock", "soft"]:
        for depth in [1, 3, 5, 10, 15, 20, 30]:
            bounds = profile(kind, depth)
            k = np.argmin(np.max(bounds / [25, 15], axis=1))
            fit = np.max(bounds / [25, 15], axis=1).min()
            print(
                kind,
                depth,
                "mm depth, best W x H",
                bounds[k].round(1),
                "mm, best fraction of nominal window",
                round(fit, 2),
            )
