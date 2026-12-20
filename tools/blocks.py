"""Jenga block pick-and-stack with wrist-camera servoing.

.venv/bin/python tools/blocks.py stack SRC_X SRC_Y DST_X DST_Y      # pick block near SRC, stack on block near DST
.venv/bin/python tools/blocks.py locate X Y                          # servo over the block near X,Y and print its grasp xy
"""
import sys, os, time, json
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pick import Arm, grab, OUT

ZS = 20           # servo height (tool z, mm)
TABLE = -20       # tool z at which the fingertips touch the table (measured)
BLOCK_H = 15      # Jenga block thickness lying flat (mm)
T = np.array([347.0, 390.0])  # wrist pixel for the block's near-end centre when the jaws straddle it
J = np.array([[1.1, 4.75], [4.9, -2.0]]); JINV = np.linalg.inv(J)


def wood(path, near_u=T[0]):
    im = cv2.imread(path)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (8, 35, 110), (32, 170, 255))
    m[400:, :] = 0  # ignore the finger / table strip at the bottom
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    best = None
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 2500: continue
        d = abs(cen[i][0] - near_u)
        if best is None or d < best[0]: best = (d, i)
    if best is None: return None
    i = best[1]
    ys, xs = np.nonzero(lab == i)
    bottom = ys.max()
    band = xs[ys > bottom - 25]  # columns of the near end
    rect = cv2.minAreaRect(np.column_stack([xs, ys]).astype(np.float32))
    return {"end": (float(band.mean()), float(bottom)), "area": int(st[i, cv2.CC_STAT_AREA]), "rect": rect}


def servo(arm, x, y, tag, yaw=90, iters=10, tol=10):
    arm.job([arm.pose(x, y, ZS, yaw=yaw, grip=1.0)], "block servo start")
    for it in range(iters):
        time.sleep(0.25); grab(f"{tag}-s{it}", ("wrist",))
        b = wood(f"{OUT}/{tag}-s{it}-wrist.jpg")
        if b is None:
            print("no block seen", flush=True); return None
        e = np.array(b["end"]) - T
        d = np.clip(-JINV @ e, -25, 25)
        print(f"{tag} iter {it} end {np.round(b['end'])} err {e.round()} move {d.round(1)} at {x:.0f},{y:.0f}", flush=True)
        if np.hypot(*e) < tol: break
        x, y = x + d[0], y + d[1]
        if not arm.job([arm.pose(round(x, 1), round(y, 1), ZS, yaw=yaw)], "block servo")["ok"]:
            return None
    return round(x, 1), round(y, 1)


def stack(sx, sy, dx, dy):
    arm = Arm(); arm.on()
    dst = servo(arm, dx, dy, "dst")
    src = servo(arm, sx, sy, "src")
    print("dst", dst, "src", src, flush=True)
    if not (dst and src): return
    zg = TABLE + 7  # grip around mid-thickness
    arm.job([arm.pose(*src, zg, yaw=90)], "descend to block"); grab("blk-low")
    arm.job([arm.grip(0.0)], "close on block"); grab("blk-closed")
    arm.job([arm.pose(*src, 45, yaw=90)], "lift block"); time.sleep(0.3); grab("blk-lift")
    zp = TABLE + BLOCK_H + 9  # bottom of carried block just above the lower block
    arm.job([arm.pose(*dst, 45, yaw=90)], "carry over target")
    arm.job([arm.pose(*dst, zp, yaw=90)], "lower onto target"); grab("blk-place")
    arm.job([arm.grip(1.0)], "release")
    arm.job([arm.pose(*dst, 45, yaw=90)], "retreat"); time.sleep(0.4); grab("blk-stacked")
    print("STACK DONE", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    v = list(map(float, sys.argv[2:]))
    if cmd == "locate":
        a = Arm(); a.on(); print(servo(a, v[0], v[1], "loc"))
    elif cmd == "stack":
        stack(*v)
