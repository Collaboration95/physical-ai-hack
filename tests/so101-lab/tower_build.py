from pathlib import Path

root = Path(__file__).resolve().parent
(root / "tower.html").write_text(
    (root / "tower.tpl")
    .read_text()
    .replace("DATA_HERE", (root / "tower_data.json").read_text())
)
