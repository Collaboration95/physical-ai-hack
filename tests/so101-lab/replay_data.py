"""Condense MuJoCo held-out trajectories for a standalone, schematic replay."""

import json

from learn import ROOT, episode


def pack():
    result = []
    for seed in [45015, 45008]:
        for a in [3, 2]:
            row, frames = episode(5, a, seed, record=True)
            assert (row["reward"] == 1) == (a == 3)
            prev = {}
            packed = []
            for i, f in enumerate(frames):
                if i != len(frames) - 1 and i < 150 and i % 2 != 0:
                    continue
                current = {}
                for j, b in enumerate(f["b"]):
                    nums = [round(x * 10) for x in b[:3]] + [
                        round(x * 1000) for x in b[3:]
                    ]
                    if j not in prev or any(
                        abs(x - y) > 2 for x, y in zip(prev[j], nums)
                    ):
                        current[j] = prev[j] = nums
                arm = [round(x * 10) for xyz in f["a"] for x in xyz]
                packed.append([round(f["t"] * 1000), arm, current])
            result.append(packed)
            print(row, "Frames", len(packed))
    (ROOT / "traces.json").write_text(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    pack()
    from fold import episode as fold_episode

    (ROOT / "paper.json").write_text(
        json.dumps(
            [fold_episode((k, 0), True) for k in [0.25, 1.0]], separators=(",", ":")
        )
    )
