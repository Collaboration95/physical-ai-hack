"""Check the four ballots and build a self-contained shortlist."""

import csv
import json
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parent
deck = json.loads((root / "shortlist.json").read_text())
assert len({a["id"] for a in deck}) == 20
for i in range(4):
    assert sorted(a["ranks"][i] for a in deck if a["ranks"][i]) == list(range(1, 11))
for a in deck:
    assert a["score"] == sum(11 - n for n in a["ranks"] if n)
    assert a["n"] == sum(bool(r) for r in a["ranks"])
assert deck == sorted(deck, key=lambda x: (-x["score"], -x["n"], x["id"]))
rows = list(csv.DictReader((root / "curling.csv").open()))
assert len(rows) == 864


def measure(hold, surface, kind):
    vals = [
        abs(float(r["land_mm"]) - float(r["goal"]))
        for r in rows
        if float(r["hold"]) == hold
        and float(r["surface"]) == surface
        and r["kind"] == kind
    ]
    assert len(vals) == 24
    return mean(vals)


data = [
    [[measure(hold, s, k) for k in ["repeat", "adjust"]] for s in [0.12, 0.25, 0.4]]
    for hold in [0.0005, 0.04]
]
print(data)
tower = list(csv.DictReader((root / "tower_trials.csv").open()))
assert len(tower) == 137
for name, gap, total, success in [
    ("hook", 0.2, 18, 12),
    ("started", 0.2, 18, 12),
    ("hook", 0, 18, 0),
    ("stock_hook", 0.2, 18, 0),
    ("flush", None, 16, 0),
]:
    grid = [
        t
        for t in tower
        if t["name"] == name and (gap is None or float(t["gap"]) == gap)
    ]
    assert len(grid) == total and sum(int(t["pass_turn"]) for t in grid) == success
(root / "shortlist.html").write_text(
    (root / "pitch.tpl")
    .read_text()
    .replace("DECK_HERE", json.dumps(deck))
    .replace("ERROR_HERE", json.dumps(data))
)
