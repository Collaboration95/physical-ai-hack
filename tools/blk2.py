"""Pale Jenga blocks on a dark wooden desk: detect, align wrist, servo, grasp, place.
.venv/bin/python tools/blk2.py detect IMG | grasp X Y | stack SX SY DX DY [--cross]"""
import sys, os, time, math, json
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pick import Arm, grab, OUT
ZS, TABLE, BH = 20, -20, 15
T = np.array([385.0, 315.0])          # die-validated grasp pixel at ZS
J = np.array([[1.1, 4.75], [4.9, -2.0]])

COLORS = {  # tuned on the overexposed wrist camera; the desk reads hue 0-15, sat ~70
    "red": [((165, 75, 120), (180, 255, 255)), ((0, 140, 90), (6, 255, 255))],
    "yellow": [((22, 25, 170), (55, 255, 255)), ((0, 0, 246), (180, 18, 255))],  # face often blown out to white
    "green": [((68, 80, 60), (96, 255, 255))],  # teal/cyan overlap in this camera
    "teal": [((68, 50, 60), (100, 255, 255))],
    "blue": [((97, 60, 90), (125, 255, 255))]}
COLOR = os.environ.get("BLOCK_COLOR", "red")

def detect(path, near=T, color=None):
    im = cv2.imread(path); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    m = np.zeros(hsv.shape[:2], np.uint8)
    sel = color or COLOR
    for name in (COLORS if sel == "any" else [sel]):
        for lo, hi in COLORS[name]: m |= cv2.inRange(hsv, lo, hi)
    m[420:, :] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    best = None
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 3000: continue
        d = np.hypot(*(cen[i] - near))
        if best is None or d < best[0]: best = (d, i)
    if best is None: return None
    i = best[1]; ys, xs = np.nonzero(lab == i)
    (cx, cy), (w, h), ang = cv2.minAreaRect(np.column_stack([xs, ys]).astype(np.float32))
    # angle of the long axis measured from image vertical, in degrees (-90..90)
    long_ang = ang if w < h else ang - 90
    if long_ang > 90: long_ang -= 180
    if long_ang < -90: long_ang += 180
    return {"c": (float(cen[i][0]), float(cen[i][1])), "tilt": float(long_ang), "area": int(st[i, cv2.CC_STAT_AREA])}

def jac(yaw):  # wrist camera rotates with the jaw yaw; J was measured near yaw 70-90
    a = math.radians(yaw - 80); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return J @ R

def servo(arm, x, y, tag, yaw=90, iters=12, tol=7):
    arm.job([arm.pose(x, y, 62, yaw=yaw, grip=0.7), arm.pose(x, y, ZS, yaw=yaw)], "blk servo start (high transit)")
    b = None
    for it in range(iters):
        time.sleep(0.25); grab(f"{tag}-s{it}", ("wrist",))
        b = detect(f"{OUT}/{tag}-s{it}-wrist.jpg")
        if b is None: print("no block"); return None
        e = np.array(b["c"]) - T
        d = np.clip(-np.linalg.solve(jac(yaw), e), -25, 25)
        print(f"{tag} it{it} c {np.round(b['c'])} tilt {b['tilt']:.0f} err {e.round()} -> {d.round(1)} at {x:.0f},{y:.0f} yaw {yaw:.0f}", flush=True)
        if np.hypot(*e) < tol:
            if abs(b["tilt"]) < 8: break
            yaw = yaw - b["tilt"]          # align jaws across the block (sign checked next iteration)
            arm.job([arm.pose(round(x,1), round(y,1), ZS, yaw=round(yaw,1))], "align yaw"); continue
        x, y = x + d[0], y + d[1]
        if not arm.job([arm.pose(round(x, 1), round(y, 1), ZS, yaw=round(yaw, 1))], "blk servo")["ok"]: return None
    return round(x, 1), round(y, 1), round(yaw, 1)

SLOW = float(os.environ.get("SLOW", 25))  # deg/s joint-speed cap for anything near contact

def descend(arm, x, y, yaw, zg, tag):
    """Fast to just above the block, then a slow capped final approach (no thump)."""
    arm.job([arm.pose(x, y, zg + 18, yaw=yaw)], "pre-contact")
    r = arm.job([arm.pose(x, y, zg, yaw=yaw, speed=SLOW)], "slow final approach")
    grab(f"{tag}-low", ("wrist", "iphone"))
    return r

def grasp(arm, x, y, tag="g"):
    s = servo(arm, x, y, tag)
    if not s: return None
    x, y, yaw = s
    descend(arm, x, y, yaw, TABLE + 7, tag)
    arm.job([arm.grip(0.0)], "close")
    arm.job([arm.pose(x, y, 45, yaw=yaw)], "lift"); time.sleep(0.4); grab(f"{tag}-lift")
    return s

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "detect": print(detect(sys.argv[2]))
    elif c == "grasp":
        a = Arm(); a.on(); print("GRASP", grasp(a, float(sys.argv[2]), float(sys.argv[3])))

def stand(arm, x, y, tag):
    """Grab a flat block by its end, lift so it pivots upright on the table, release, back off."""
    s = servo(arm, x, y, tag)
    if not s: return None
    x, y, yaw = s
    zg = float(os.environ.get("ZG", TABLE + 8))
    descend(arm, x, y, yaw, zg, tag)
    arm.job([arm.grip(0.0)], "close"); g1 = arm.state()["gripper_opening"]
    dx = float(os.environ.get("ARC", 35))  # swing the grip over the far (pivot) end while lifting
    arm.job([arm.pose(x + dx * 0.5, y, 22, yaw=yaw, speed=SLOW * 2), arm.pose(x + dx, y, 52, yaw=yaw, speed=SLOW * 2)], "arc lift"); g2 = arm.state()["gripper_opening"]; grab(f"{tag}-up", ("wrist", "iphone"))
    print(f"GRIP closed {g1:.3f} lifted {g2:.3f}", flush=True)
    arm.job([arm.grip(1.0)], "release")
    arm.job([arm.pose(x, y, 62, yaw=yaw)], "straight up"); time.sleep(0.4); grab(f"{tag}-stood")
    return s

if __name__ == "__main__" and sys.argv[1] == "stand":
    a = Arm(); a.on(); print("STOOD", stand(a, float(sys.argv[2]), float(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "st"))
