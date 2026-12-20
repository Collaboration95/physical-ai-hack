"""Knock over a hand-set domino line with one guarded tap.

  .venv/bin/python tools/domino.py find X Y            # hover over the end domino near X,Y, lock onto its top, print x,y
  .venv/bin/python tools/domino.py tap X Y DIR [H]     # tap the domino at X,Y, pushing along +y (DIR=1) or -y (DIR=-1)
  .venv/bin/python tools/domino.py run X Y DIR [H]     # find + tap + filmed frames

Geometry: tool z = -20 is the tabletop, so fingertip height above the table is z + 20. A standing Jenga
domino is ~75 mm tall (top at tool z ~55). We look down from z=75 (same ~20 mm look-down gap as the
validated table-level servo), and tap the upper half at tool z ~30 (fingertips ~50 mm above the table).
The tap starts 45 mm outside the domino on the chain axis, so position error along y never causes a hit
from above, and x error up to about +/-10 mm still lands on the 25 mm face.
"""
import sys, os, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pick import Arm, grab, OUT
import blk2

LOOK_Z = 75
SAFE_Z = 78


def find(arm, x, y, tag="dom", tol=8, iters=10):
    os.environ.setdefault("BLOCK_COLOR", "any")
    yaw = Arm.yaw_for(x, y, LOOK_Z) or 90
    r = arm.job([arm.pose(x, y, SAFE_Z, yaw=yaw, grip=0.0)], "domino look")
    if not r["ok"]:
        print("ABORT look pose not reachable", r["result"]); return None
    for it in range(iters):
        time.sleep(0.25); grab(f"{tag}-f{it}", ("wrist",))
        b = blk2.detect(f"{OUT}/{tag}-f{it}-wrist.jpg", color="any")
        if b is None:
            print("ABORT no domino top seen"); return None
        e = np.array(b["c"]) - blk2.T
        print(f"{tag} it{it} top {np.round(b['c'])} err {e.round()} at {x:.0f},{y:.0f}", flush=True)
        if np.hypot(*e) < tol:
            return round(x, 1), round(y, 1)
        d = np.clip(-np.linalg.solve(blk2.jac(yaw), e), -20, 20)
        x, y = x + d[0], y + d[1]
        r = arm.job([arm.pose(round(x, 1), round(y, 1), LOOK_Z, yaw=yaw)], "domino servo")
        if not r["ok"]:
            print("ABORT servo move limited"); return None
    print("ABORT servo did not converge"); return None   # never act on an unconverged lock


def tap(arm, x, y, direction=1, h=30, tag="dom", speed=60, axis="y"):
    """Push along the chain axis ('x' = radial, away from the base when direction=+1; 'y' = sideways)."""
    def at(off):  # point offset along the chain axis from the domino centre
        return (x + off, y) if axis == "x" else (x, y + off)
    sx, sy = at(-direction * 45); ex, ey = at(direction * 12)
    steps = [arm.pose(sx, sy, SAFE_Z, grip=0.0),   # above, outside the line
             arm.pose(sx, sy, h)]                   # drop beside the end domino (nothing below)
    r = arm.job(steps, "tap approach")
    if not r["ok"]:
        print("ABORT approach limited", str(r["result"])[:300]); return False
    grab(f"{tag}-pre", ("iphone",))
    r = arm.job([arm.pose(ex, ey, h, speed=speed)], "tap")
    time.sleep(1.5); grab(f"{tag}-after")
    arm.job([arm.pose(ex, ey, SAFE_Z)], "tap retreat up")
    print("TAPPED", r["ok"], r["tool_mm"]); return True


if __name__ == "__main__":
    cmd, v = sys.argv[1], list(map(float, sys.argv[2:]))
    arm = Arm(); arm.on()
    if cmd == "find":
        print("FOUND", find(arm, v[0], v[1]))
    elif cmd == "tap":
        tap(arm, v[0], v[1], int(v[2]), v[3] if len(v) > 3 else 30, axis=os.environ.get("AXIS", "y"))
    elif cmd == "run":
        f = find(arm, v[0], v[1])
        if f: tap(arm, f[0], f[1], int(v[2]), v[3] if len(v) > 3 else 30, axis=os.environ.get("AXIS", "y"))
