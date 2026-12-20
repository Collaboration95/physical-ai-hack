"""Run paired sensitivity tests for the tower motion. No hardware."""

import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from tower import run


def trials():
    for stock in [False, True]:
        for depth in [0, 1, 3, 5]:
            for gap in [0, 0.2]:
                yield {
                    "name": "flush",
                    "stock": stock,
                    "hook": False,
                    "offset": 0,
                    "depth": depth,
                    "gap": gap,
                    "close": 0.106 if stock else 0.195,
                    "dy": -2 if stock else 0,
                }
    for name in ["started", "hook", "stock_hook"]:
        stock = name == "stock_hook"
        for gap, dy, zh, mu in product(
            [0.0, 0.2], [-1.0, 0.0, 1.0], [-1.0, 0.0, 1.0], [0.25, 0.45]
        ):
            yield {
                "name": name,
                "stock": stock,
                "hook": name != "started",
                "offset": 27,
                "depth": 13,
                "gap": gap,
                "close": 0.106 if stock else 0.195,
                "dy": dy - 2 if stock else dy,
                "zh": zh,
                "mu": mu,
            }
    for dt, gap in product([0.001, 0.002], [0.0, 0.2]):
        yield {"name": "timestep", "dt": dt, "gap": gap}
    for pad, twist in product([0.45, 0.8, 1.0], [0.0001, 0.001, 0.005]):
        yield {"name": "grip", "pad": pad, "twist": twist}


def trial(params):
    config = params.copy()
    config.pop("name")
    return params | run(**config)


if __name__ == "__main__":
    cases = list(trials())
    with ProcessPoolExecutor(7) as p, Path("tower_trials.csv").open("w") as out:
        writer = None
        for row in p.map(trial, cases):
            if writer is None:
                writer = csv.DictWriter(
                    out,
                    fieldnames=list(
                        dict.fromkeys([k for c in cases for k in c] + list(row))
                    ),
                )
                writer.writeheader()
            writer.writerow(row)
            out.flush()
