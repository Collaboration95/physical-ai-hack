"""Calibrate the overhead iPhone to arm coordinates on the table plane, then locate coloured blocks.

  .venv/bin/python tools/iphone_cal.py calib "x,y x,y ..."   # touch fingertips at these table points, fit homography
  .venv/bin/python tools/iphone_cal.py locate [IMG]           # coloured blocks in the iPhone frame -> arm x,y (mm)

The gripper is found automatically: it is the lowest-in-image part of the difference from a frame taken
with the arm parked at home (the iPhone looks back toward the base, so the gripper is nearest the camera).
"""
import sys, os, json, time
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pick import Arm, grab, OUT, rua

MODEL = f"{OUT}/iphone_homography.json"
TOUCH_Z = -12       # fingertips just above the table (table contact is ~ -20)
UP_Z = 40


def gripper_pixel(base_path, path, tag):
    a = cv2.cvtColor(cv2.imread(base_path), cv2.COLOR_BGR2GRAY)
    b = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2GRAY)
    d = cv2.GaussianBlur(cv2.absdiff(a, b), (5, 5), 0)
    m = (d > 35).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))  # drop thin cables, keep the gripper board
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return None
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    ys, xs = np.nonzero(lab == i)
    bottom = ys.max()
    band = xs[ys >= bottom - 6]
    px = (float(np.median(band)), float(bottom))
    vis = cv2.imread(path); cv2.circle(vis, (int(px[0]), int(px[1])), 6, (0, 0, 255), 2)
    cv2.imwrite(f"{OUT}/{tag}-mark.jpg", vis)
    return px


def calib(points):
    arm = Arm(); arm.on()
    arm.job([{"arms": {"arm": {"kind": "rehome"}}}], "home for baseline"); time.sleep(0.6)
    grab("cal-base", ("iphone",))
    pairs = []
    for i, (x, y) in enumerate(points):
        r = arm.job([arm.pose(x, y, UP_Z, grip=0.0), arm.pose(x, y, TOUCH_Z)], f"cal touch {x},{y}")
        if not r["ok"]:
            print("skip (limited)", x, y); arm.job([arm.pose(x, y, UP_Z)], "up"); continue
        time.sleep(0.5); grab(f"cal{i}", ("iphone",))
        ax, ay = r["tool_mm"][0], r["tool_mm"][1]       # use where the arm actually is, not the request
        arm.job([arm.pose(x, y, UP_Z)], "up")
        arm.job([{"arms": {"arm": {"kind": "rehome"}}}], "home")
        px = gripper_pixel(f"{OUT}/cal-base-iphone.jpg", f"{OUT}/cal{i}-iphone.jpg", f"cal{i}")
        print("point", i, (x, y), "achieved", (ax, ay), "pixel", px, flush=True)
        if px: pairs.append((px, (ax, ay)))
    if len(pairs) < 4:
        print("not enough points", len(pairs)); return
    P = np.float32([p for p, _ in pairs]); W = np.float32([w for _, w in pairs])
    H, _ = cv2.findHomography(P, W, 0)
    pred = cv2.perspectiveTransform(P[None], H)[0]
    err = np.linalg.norm(pred - W, axis=1)
    print("reprojection error mm: mean %.1f max %.1f" % (err.mean(), err.max()))
    json.dump({"H": H.tolist(), "pairs": [[list(map(float, p)), list(map(float, w))] for p, w in pairs]}, open(MODEL, "w"))


COL = {"red": [((0, 120, 70), (8, 255, 255)), ((170, 120, 70), (180, 255, 255))],
       "orange": [((9, 120, 120), (18, 255, 255))], "yellow": [((20, 110, 110), (35, 255, 255))],
       "green": [((40, 90, 50), (85, 255, 255))], "blue": [((90, 90, 90), (115, 255, 255))]}


def locate(img=None):
    H = np.array(json.load(open(MODEL))["H"])
    if img is None:
        grab("loc", ("iphone",)); img = f"{OUT}/loc-iphone.jpg"
    hsv = cv2.cvtColor(cv2.imread(img), cv2.COLOR_BGR2HSV)
    out = []
    for name, rngs in COL.items():
        m = np.zeros(hsv.shape[:2], np.uint8)
        for lo, hi in rngs: m |= cv2.inRange(hsv, lo, hi)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab, st, cen = cv2.connectedComponentsWithStats(m)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < 250: continue
            ys, xs = np.nonzero(lab == i)
            bottom = ys.max(); fx = float(np.median(xs[ys >= bottom - 4]))   # where the block meets the table
            w = cv2.perspectiveTransform(np.float32([[[fx, bottom]]]), H)[0][0]
            out.append({"color": name, "px": [round(fx), int(bottom)], "xy": [round(float(w[0]), 1), round(float(w[1]), 1)]})
    out.sort(key=lambda d: (d["xy"][0]))
    for d in out: print(d)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "calib":
        calib([tuple(map(float, p.split(","))) for p in sys.argv[2].split()])
    elif sys.argv[1] == "locate":
        locate(sys.argv[2] if len(sys.argv) > 2 else None)
