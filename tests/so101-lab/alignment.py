"""Estimate sensitivity to placement error along rows. Fixed push on a 75 mm setup."""

import csv
import itertools
from concurrent.futures import ProcessPoolExecutor

from learn import ROOT, episode
from stress import alternate


def aligned(spec):
    grip, offset, index = spec
    m = alternate(75, grip)
    out = episode(5, 3, 220000 + index, rig=(m, 75, 90, 55), bias_mm=offset)
    return dict(grip=grip, bias_mm=offset, **out)


if __name__ == "__main__":
    offsets = [-20, -15, -10, -5, 0, 5, 10, 15, 20]
    with ProcessPoolExecutor(max_workers=5) as pool:
        rows = list(
            pool.map(
                aligned,
                itertools.product(["soft", "stock"], offsets, range(50)),
                chunksize=25,
            )
        )
    with open(ROOT / "alignment.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    print("Alignment bias (mm) along the lane, 50 trials per cell", offsets)
    for grip in ["soft", "stock"]:
        print(
            grip,
            [
                sum(
                    r["reward"] == 1
                    for r in rows
                    if r["grip"] == grip and r["bias_mm"] == off
                )
                for off in offsets
            ],
        )
