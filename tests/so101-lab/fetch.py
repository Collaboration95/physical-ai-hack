"""Acquire the SO-101 assets referenced by Hebbian RUA's MuJoCo fixture."""

import concurrent.futures
import hashlib
import pathlib
import subprocess
import tomllib

pin = tomllib.loads(pathlib.Path("assets.toml").read_text())
url = f"https://raw.githubusercontent.com/{pin['repository']}/{pin['revision']}/{pin['asset_directory']}/"


def fetch(name):
    p = pathlib.Path("model") / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        subprocess.run(
            ["curl", "-sSfL", "--retry", "3", url + name, "-o", str(p)], check=True
        )
    if name in pin["files"]:
        assert hashlib.sha256(p.read_bytes()).hexdigest() == pin["files"][name], name
    print(p, p.stat().st_size, flush=True)


with concurrent.futures.ThreadPoolExecutor(6) as ex:
    list(ex.map(fetch, ["robot-soft-gripper-camera.xml", *pin["files"]]))
