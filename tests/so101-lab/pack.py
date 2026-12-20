import csv
import json
from pathlib import Path

from verify import compare

base = Path(__file__).resolve().parent
with (base / "training.csv").open() as f:
    r = list(csv.DictReader(f))
# Keep each sweep balanced across size and row spacing and across all eight actions.
sweeps = [[[0] * 8 for _ in range(50)] for c in range(6)]
for row in r:
    sweeps[int(row["ctx"])][int(row["seed"]) % 1000][int(row["action"])] = int(
        row["reward"]
    )
with (base / "stress.csv").open() as f:
    rows = list(csv.DictReader(f))
matrix = {
    g: [
        [
            sum(
                int(x["reward"]) > 0
                for x in rows
                if x["grip"] == g and int(x["height"]) == h and int(x["space"]) == s
            )
            for s in [45, 50, 55, 60, 65]
        ]
        for h in [45, 50, 55, 60, 65, 75]
    ]
    for g in ["stock", "soft"]
}
html = (
    (base / "board.tpl")
    .read_text()
    .replace("DATAHERE", (base / "traces.json").read_text())
    .replace("FOLDDATA", (base / "paper.json").read_text())
    .replace("SWEEPS", json.dumps(sweeps, separators=(",", ":")))
    .replace("STRESSDATA", json.dumps(matrix, separators=(",", ":")))
)

for i, score in enumerate(compare()):
    html = html.replace(f"SCORE{i}", str(score)).replace(
        f"PERCENT{i}", str(round(score / 6, 5))
    )
(base / "replay.html").write_text(html)
