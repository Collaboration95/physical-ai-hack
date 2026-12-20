#!/usr/bin/env python3
"""Ask a fast OpenAI vision model whether the gripper is holding something.

gripper_opening is not a grasp signal on this arm (the soft fingers squeeze
flat to ~0.004 whether or not anything is held), so after a lift we show the
wrist and iPhone frames to a vision model instead.

    python3 tools/grasp_judge.py <wrist.jpg> <iphone.jpg>
    python3 tools/grasp_judge.py p1lift          # .arm-local/pick/p1lift-{wrist,iphone}.jpg

    from grasp_judge import judge
    judge("p1lift") -> {"held": False, "confidence": 0.9, "reason": "...", ...}

Judge only frames taken after the lift. On a frame taken with the gripper
closed down at the paper (p2closed) the model said held=True: the keychain
filled the wrist view and only the lift (p2lift) showed it had not been picked.

Model: gpt-5.6-terra, picked on 20 Dec 2026 as the fastest of the vision
models tried (about 1.6-2.3 s a call). Override with GRASP_JUDGE_MODEL and
GRASP_JUDGE_EFFORT.

Read-only: this never talks to the arm.
"""
import base64
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PICK_DIR = ROOT / ".arm-local" / "pick"
MODEL = os.environ.get("GRASP_JUDGE_MODEL", "gpt-5.6-terra")
DEFAULT_Q = "Is the gripper holding an object off the table?"

SYSTEM = (
    "You judge grasps for a small SO-101 robot arm with a two-finger soft gripper. "
    "Image 1 is the wrist camera: the two dark gripper fingers are at the bottom of the frame "
    "and the camera looks past them. Image 2 is a fixed iPhone camera looking down at the table "
    "from the front. An object counts as held only if it is clamped between the fingertips and "
    "clearly not resting on the table or paper. An object merely visible beyond the fingers, "
    "or still lying on the table, is not held. Answer the question strictly about the images."
)
SCHEMA = {
    "type": "object",
    "properties": {
        "held": {"type": "boolean"},
        "confidence": {"type": "number"},
        "reason": {"type": "string"},
    },
    "required": ["held", "confidence", "reason"],
    "additionalProperties": False,
}


def _api_key():
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key
    for line in (ROOT / ".env").read_text().splitlines():
        name, _, val = line.partition("=")
        if name.strip() == "OPENAI_API_KEY":
            return val.strip().strip('"').strip("'")
    raise RuntimeError("OPENAI_API_KEY not found in environment or .env")


def _resolve(tag_or_paths):
    if isinstance(tag_or_paths, (list, tuple)):
        return [Path(p) for p in tag_or_paths]
    p = Path(tag_or_paths)
    if p.suffix.lower() in (".jpg", ".jpeg", ".png"):
        return [p]
    return [PICK_DIR / f"{tag_or_paths}-wrist.jpg", PICK_DIR / f"{tag_or_paths}-iphone.jpg"]


def _data_url(path):
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def judge(tag_or_paths, question=DEFAULT_Q, model=None, detail="auto", timeout=30):
    """Return {"held", "confidence", "reason", "model", "latency_s"}.

    tag_or_paths: a tag like "p1lift" (uses .arm-local/pick/<tag>-wrist.jpg and
    -iphone.jpg), or a list of image paths with the wrist frame first.
    """
    model = model or MODEL
    paths = _resolve(tag_or_paths)
    for p in paths:
        if not p.exists():
            raise FileNotFoundError(p)
    content = [{"type": "text", "text": question + " Reply as JSON: held, confidence 0-1, one-sentence reason."}]
    content += [{"type": "image_url", "image_url": {"url": _data_url(p), "detail": detail}} for p in paths]
    body = {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": content}],
        "response_format": {"type": "json_schema", "json_schema": {"name": "grasp", "strict": True, "schema": SCHEMA}},
    }
    if model.startswith("gpt-5"):
        body["reasoning_effort"] = os.environ.get("GRASP_JUDGE_EFFORT", "low")
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + _api_key(), "Content-Type": "application/json"},
    )
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            resp = json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"OpenAI {e.code}: {e.read().decode()[:400]}") from None
    out = json.loads(resp["choices"][0]["message"]["content"])
    out["confidence"] = float(out["confidence"])
    out["model"] = model
    out["latency_s"] = round(time.monotonic() - t0, 2)
    return out


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 2
    target = argv[0] if len(argv) == 1 else argv
    print(json.dumps(judge(target)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
