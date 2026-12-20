"""Automatic grasp sweep on the red die: servo -> grasp -> lift -> judge, stop on first hold.

.venv/bin/python tools/sweep.py
"""
import json, re, subprocess, sys, os, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = f"{ROOT}/.venv/bin/python"
# (tx, ty, zg): servo target pixel at zs=20 and grasp tool-z. Between die4 (330) and die5 (265) rows.
CANDS = [(370, 295, -12), (370, 310, -12), (360, 285, -8), (380, 300, -16), (370, 320, -8), (355, 275, -12)]
x, y = 280, -5
results = []
for i, (tx, ty, zg) in enumerate(CANDS):
    tag = f"sw{i}"
    out = subprocess.run([PY, "tools/servo.py", str(x), str(y), "--zs", "20", "--tx", str(tx), "--ty", str(ty),
                          "--zg", str(zg), "--tag", tag], cwd=ROOT, capture_output=True, text=True).stdout
    m = re.search(r"RESULT grasp at ([-\d.]+) ([-\d.]+) red before (\(.*?\)|None) red after lift (\(.*?\)|None)", out)
    if not m:
        print("attempt", i, "no result\n", out[-600:], flush=True); continue
    x, y = float(m.group(1)), float(m.group(2))
    after = eval(m.group(4))
    j = subprocess.run([PY, "tools/grasp_judge.py", f".arm-local/pick/{tag}-lift-wrist.jpg",
                        f".arm-local/pick/{tag}-lift-iphone.jpg"], cwd=ROOT, capture_output=True, text=True).stdout
    try: jd = json.loads(j[j.index("{"):])
    except Exception: jd = {"raw": j[-300:]}
    # Held die stays big and low in the wrist view after lifting (it moves up and shrinks when left behind).
    red_held = bool(after and after[2] > 6000 and after[1] > 250)
    rec = {"i": i, "tx": tx, "ty": ty, "zg": zg, "at": [x, y], "red_after": after, "red_held": red_held, "judge": jd}
    results.append(rec); print(json.dumps(rec), flush=True)
    open(f"{ROOT}/.arm-local/pick/sweep.jsonl", "a").write(json.dumps(rec) + "\n")
    if jd.get("held") and red_held:
        print("SUCCESS", rec, flush=True); break
    if after is None:
        print("die lost from wrist view; stopping", flush=True); break
