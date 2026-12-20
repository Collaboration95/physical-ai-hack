"""Wrist-camera visual servo onto a red object (the keychain die), then grasp and lift.

Run with the venv python (needs cv2):  .venv/bin/python tools/servo.py [x y] [--tx 368 --ty 330]
"""
import argparse, sys, time, os
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pick import Arm, grab, OUT

# Wrist-image Jacobian measured at tool z≈27-30 mm: pixels per mm of gripper motion.
J = np.array([[1.1, 4.75],   # du/dx, du/dy
              [4.9, -2.0]])  # dv/dx, dv/dy (dv/dx re-measured on the arm)
JINV = np.linalg.inv(J)


def red(path):
    im = cv2.imread(path)
    if im is None: return None
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (0, 120, 80), (8, 255, 255)) | cv2.inRange(hsv, (170, 120, 80), (180, 255, 255))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(m)
    if n < 2: return None
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    if stats[i, cv2.CC_STAT_AREA] < 300: return None
    return (float(cent[i][0]), float(cent[i][1]), int(stats[i, cv2.CC_STAT_AREA]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xy", nargs="*", type=float, default=[240, -60])
    ap.add_argument("--tx", type=float, default=368); ap.add_argument("--ty", type=float, default=330)
    ap.add_argument("--zs", type=float, default=30); ap.add_argument("--zg", type=float, default=-12)
    ap.add_argument("--tag", default="die")
    a_ = ap.parse_args()
    arm = Arm(); arm.on()
    x, y = a_.xy
    arm.job([arm.pose(x, y, a_.zs, grip=1.0)], "servo start")
    for it in range(12):
        time.sleep(0.25); tag = f"{a_.tag}-s{it}"; grab(tag, ("wrist",))
        c = red(f"{OUT}/{tag}-wrist.jpg")
        if c is None:
            print("no red blob; widening", flush=True); x += 12
            arm.job([arm.pose(x, y, a_.zs)], "search"); continue
        e = np.array([c[0] - a_.tx, c[1] - a_.ty])
        d = -JINV @ e  # gripper move (mm) that cancels the pixel error
        d = np.clip(d, -40, 40)
        print(f"iter {it} blob {c[0]:.0f},{c[1]:.0f} area {c[2]} err {e.round(0)} move {d.round(1)} at {x:.0f},{y:.0f}", flush=True)
        if np.hypot(*e) < 8: break
        x, y = x + d[0], y + d[1]
        if not arm.job([arm.pose(round(x, 1), round(y, 1), a_.zs)], "servo step")["ok"]:
            print("step failed; stopping servo"); x, y = x - d[0], y - d[1]; break
    before = red(f"{OUT}/{tag}-wrist.jpg")
    arm.job([arm.pose(round(x, 1), round(y, 1), a_.zg)], "descend"); time.sleep(0.2); grab(f"{a_.tag}-low")
    arm.job([arm.grip(0.0)], "close"); time.sleep(0.2); grab(f"{a_.tag}-closed")
    arm.job([arm.pose(round(x, 1), round(y, 1), 45)], "lift"); time.sleep(0.5); grab(f"{a_.tag}-lift")
    after = red(f"{OUT}/{a_.tag}-lift-wrist.jpg")
    print("RESULT grasp at", round(x, 1), round(y, 1), "red before", before, "red after lift", after,
          "grip", round(arm.state()["gripper_opening"], 3), flush=True)


if __name__ == "__main__":
    main()
