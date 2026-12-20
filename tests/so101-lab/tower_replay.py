"""Render compact sampled poses from actual free-body simulations to offline HTML."""

import json

import numpy as np

from kinematics import ROOT, axis
from tower import run


def capture(params):
    frames = []
    prev = {}

    def record(m, d, phase, drift):
        # Joint pivots, gripper body frames, 54 box poses. Millimetres relative to shoulder.
        origin = np.array([axis[0], 0.0, 0.0])

        def xyz(p):
            return np.round(1000 * (p - origin), 1).tolist()

        def transform(body):
            return [*xyz(body.xpos), *body.xquat.round(4).tolist()]

        arm = [xyz(v) for v in d.xanchor[:5]]
        arm.extend(
            transform(d.body(k)) for k in ["gripper_link", "moving_jaw_so101_v1_link"]
        )
        change = []
        for i, v in enumerate(d.qpos[6:].reshape(54, 7)):
            a = [*xyz(v[:3]), *v[3:].round(3).tolist()]
            if a != prev.get(i):
                change.append([i, *a])
            prev[i] = a
        frames.append([round(d.time, 3), phase, round(float(drift), 1), arm, change])

    stats = run(record=record, **params)
    print(params, stats, flush=True)
    return {"frames": frames, "params": params, "result": stats}


if __name__ == "__main__":
    data = [
        capture(p)
        for p in [
            {},
            {"hook": False},
            {"hook": False, "offset": 0, "depth": 1},
            {"gap": 0},
            {"stock": True, "dy": -2, "close": 0.106},
        ]
    ]
    assert [s["result"]["pass_turn"] for s in data] == [1, 1, 0, 0, 0]
    (ROOT / "tower_data.json").write_text(json.dumps(data, separators=(",", ":")))
