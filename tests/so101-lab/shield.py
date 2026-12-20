"""Feasibility study of a harder variant: push the middle brick of a pair of lines sideways."""

from functools import lru_cache

import numpy as np

from kinematics import pose
from pilot import moves


def cut(h=0.038, r=0.175, side=1, pitch=87, roll=0, extension=0.115):
    states = []
    for x, y, z, p, t in [
        (r, 0, 0.115, 65, 0.45),
        (r, 0, h, pitch, 1.12),
        (r, side * extension, h, pitch, 1.38),
        (r, 0, h, pitch, 1.38),
        (r, 0, 0.115, 65, 1.12),
    ]:
        q, err, n, pos = pose(np.hypot(x, y), z, p, np.degrees(np.arctan2(y, x)), roll)
        assert err < 0.0001 and not n, (q, err, n)
        states.append((q, t))
    return states


@lru_cache(None)
def traj(h, pitch, roll, extension, side):
    return np.array(
        list(
            moves(
                cut(h, side=side, pitch=pitch, roll=roll, extension=extension), 0.0015
            )
        )
    )
