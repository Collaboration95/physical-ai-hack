"""Audit the saved trials and spot-check the physics. No external services."""

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def compare():
    train = rows("training.csv")
    tests = rows("holdout.csv")
    policy = json.loads((ROOT / "policy.json").read_text())
    q = np.zeros((6, 8))
    n = np.zeros_like(q)
    for r in train:
        pair = int(r["ctx"]), int(r["action"])
        q[pair] += int(r["reward"])
        n[pair] += 1
    assert np.all(n == 50) and len(train) == 2400
    assert {r["seed"] for r in train}.isdisjoint(r["seed"] for r in tests)
    assert np.allclose(q / n, policy["q"])
    fixed = policy["global_best"]
    assert fixed == np.argmax((q / n).mean(axis=0))
    assert np.allclose(np.max(q / n, axis=1), (q / n)[np.arange(6), policy["best"]])
    choices = {
        (int(r["ctx"]), int(r["seed"]), int(r["action"])): int(r["reward"])
        for r in tests
    }
    assert len(choices) == len(tests)
    records = []
    for c in range(6):
        for i in range(100):
            seed = 40000 + c * 1000 + i
            a = int(np.random.default_rng(seed + 643900).integers(8))
            records.append(
                [choices[c, seed, t] > 0 for t in [a, policy["best"][c], fixed]]
            )
    scores = np.array(records)
    return [int(x) for x in scores.sum(0)]


if __name__ == "__main__":
    scores = compare()
    print("Random, per setup, single push:", scores)
    for f, count in [
        ("stress.csv", 6000),
        ("alignment.csv", 900),
        ("fold.csv", 200),
        ("arm.csv", 120),
        ("lanes.csv", 2000),
    ]:
        assert len(rows(f)) == count
    if "--physics" in sys.argv:
        import alignment
        import fold
        import lanes
        import learn
        import stress

        for f, fn in [
            (
                "training.csv",
                lambda r: learn.episode(
                    int(r["ctx"]), int(r["action"]), int(r["seed"])
                ),
            ),
            (
                "holdout.csv",
                lambda r: learn.episode(
                    int(r["ctx"]), int(r["action"]), int(r["seed"])
                ),
            ),
            (
                "stress.csv",
                lambda r: stress.sample(
                    (
                        int(r["height"]),
                        int(r["space"]),
                        r["grip"],
                        int(r["seed"]) % 1000,
                    )
                ),
            ),
            (
                "alignment.csv",
                lambda r: alignment.aligned(
                    (r["grip"], int(r["bias_mm"]), int(r["seed"]) % 1000)
                ),
            ),
            (
                "fold.csv",
                lambda r: fold.episode((float(r["strength"]), int(r["seed"]))),
            ),
            (
                "arm.csv",
                lambda r: lanes.run(
                    (
                        int(r["trial"]),
                        int(r["spacing_mm"]),
                        r["bridge"] == "out",
                        True,
                        int(r["noise_mm"]),
                    )
                ),
            ),
            (
                "lanes.csv",
                lambda r: lanes.run(
                    (
                        int(r["trial"]),
                        int(r["spacing_mm"]),
                        r["bridge"] == "out",
                        False,
                        int(r["noise_mm"]),
                    )
                ),
            ),
        ]:
            rr = rows(f)
            for j in np.linspace(0, len(rr) - 1, 6, dtype=int):
                q = fn(rr[j])
                for key in q:
                    assert str(q[key]) == rr[j][key], (f, key, rr[j][key], q[key])
            print("Replayed six samples from", f)
