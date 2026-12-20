"""Reusable SO-101 motion helper: Cartesian pose moves, gripper, camera grabs.

Usage from Python:  from pick import Arm;  arm = Arm(); arm.on(); arm.to(200, 0, 60); arm.off()
CLI:                python3 tools/pick.py calib   -> sweep over the paper, save iPhone frames
"""
import json, math, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, ".arm-local", "pick")
os.makedirs(OUT, exist_ok=True)
ENV = dict(os.environ, PATH=f"{ROOT}/.venv/bin:" + os.environ["PATH"],
           RUA_API_URL="http://127.0.0.1:8792", HEBBIAN_NO_UPDATE_CHECK="1")
DOWN = [0, 0, -1]
LOG = open(os.path.join(OUT, "moves.jsonl"), "a")
# Sag/hysteresis correction fitted from moves.jsonl (tools/accuracy.py). ACCURACY=0 disables it.
ACCURACY = os.environ.get("ACCURACY", "1") != "0"
_LAST = None          # previous target, for the move-direction term
_TARGETS = []         # uncompensated targets of the poses in the job being built
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from accuracy import compensate as _compensate
except Exception:
    ACCURACY = False


def rua(*args, job=None, timeout=60):
    p = subprocess.run(["rua", *args], input=json.dumps(job) if job else None,
                       text=True, capture_output=True, timeout=timeout, env=ENV)
    out = p.stdout.strip()
    try:
        data = json.loads(out) if out else None
    except json.JSONDecodeError:
        data = out
    if p.returncode:
        return {"error": p.stderr.strip()[-800:], "stdout": data}
    return data


def grab(tag, cams=("iphone", "workspace", "wrist")):
    for c in cams:
        subprocess.run(["curl", "-s", "--max-time", "2", "-o", f"{OUT}/{tag}-{c}.jpg",
                        f"http://127.0.0.1:8793/api/cameras/{c}"])


class Arm:
    def state(self):
        s = rua("state", "--raw")
        a = s["arms"][0]
        a["deg"] = [round(math.degrees(x), 1) for x in a["measured_joints"]]
        return a

    def on(self):
        s = rua("session", "status")
        if not (isinstance(s, dict) and s.get("phase", {}).get("state") not in (None, "ended")):
            rua("connect", "--no-record")
        a = self.state()
        if a["mode"] == "disabled":
            r = rua("enable", "arm")
            time.sleep(0.4)
            return r
        return a["mode"]

    def off(self):
        r = rua("disable", "arm")  # returns home, then torque off
        rua("disconnect")
        return r

    def job(self, steps, purpose="pick"):
        t = time.time()
        r = rua("job", "run", "-", "--purpose", purpose, job={"steps": steps}, timeout=90)
        a = self.state()
        rec = {"t": t, "dt": round(time.time() - t, 2), "purpose": purpose, "steps": steps,
               "targets_mm": list(_TARGETS), "compensated": ACCURACY,
               "ok": isinstance(r, dict) and r.get("phase", {}).get("state") == "completed",
               "result": r if not (isinstance(r, dict) and r.get("ok")) else None,
               "tool_mm": [round(v * 1000, 1) for v in (a.get("tool") or {}).get("position", [])],
               "grip": a.get("gripper_opening"), "deg": a["deg"], "fault": a.get("fault")}
        LOG.write(json.dumps(rec) + "\n"); LOG.flush(); _TARGETS.clear()
        print(purpose, "ok" if rec["ok"] else "FAIL", rec["dt"], "s tool", rec["tool_mm"],
              "grip", rec["grip"] and round(rec["grip"], 2), "" if rec["ok"] else str(r)[:600], flush=True)
        return rec

    @staticmethod
    def yaw_for(x, y, z, approach=DOWN):
        """First jaw yaw the IK can reach exactly, closest to radial alignment."""
        base = math.degrees(math.atan2(y, x)) + 90
        cands = [(base + d) % 360 for d in (0, 180, 20, -20, 40, -40, 60, -60, 90)]
        req = {"arm": "arm", "poses": [{"pose": {"position_mm": [x, y, z],
               "orientation": {"approach": approach, "jaw_yaw_degrees": c}}} for c in cands]}
        r = rua("preview-pose", "-", job=req)
        for c, res in zip(cands, (r or {}).get("results", [])):
            pr = res.get("answer", {}).get("projection")
            if pr and pr.get("outcome", {}).get("within_tolerance"):
                return round(c, 1)
        return None

    @staticmethod
    def pose(x, y, z, yaw=None, approach=DOWN, grip=None, secs=None, speed=None):
        if yaw is None:
            yaw = Arm.yaw_for(x, y, z, approach)
        global _LAST
        _TARGETS.append([x, y, z])
        if ACCURACY:
            cx, cy, cz = _compensate(x, y, z, prev=_LAST)
            _LAST = (x, y, z)
            x, y, z = round(cx, 2), round(cy, 2), round(cz, 2)
        goal = {"position_mm": [x, y, z]}
        if yaw is not None:
            goal["orientation"] = {"approach": approach, "jaw_yaw_degrees": yaw}
        else:  # out of exact straight-down reach: adopt the IK's own near-down orientation
            r = rua("preview-pose", "-", job={"arm": "arm", "poses": [{"pose": {"position_mm": [x, y, z]}}]})
            o = r["results"][0]["answer"].get("projection", {}).get("outcome", {})
            if not o.get("within_tolerance"):
                raise ValueError(f"no reachable pose at {x},{y},{z}")
            ori = o["pose"]["orientation"]
            goal["orientation"] = {"approach": [round(v, 4) for v in ori["approach"]],
                                   "jaw_yaw_degrees": round(ori["jaw_yaw_degrees"], 2)}
        g = {"goal": goal}
        if grip is not None: g["gripper_opening"] = grip
        if secs: g["at_seconds"] = secs
        if speed: g["max_joint_speed_degrees_per_second"] = speed
        return {"arms": {"arm": g}}

    @staticmethod
    def grip(v):
        return {"arms": {"arm": {"gripper_opening": v}}}

    def to(self, x, y, z, **kw):
        return self.job([self.pose(x, y, z, **kw)], f"move to {x},{y},{z}")

    def home(self):
        return self.job([{"arms": {"arm": {"kind": "rehome"}}}], "rehome")

    def pick(self, x, y, z_grasp=15, yaw=None, hover=80, lift=80, open_=1.0, close=0.0):
        if yaw is None:
            yaw = self.yaw_for(x, y, z_grasp)
        steps = [self.pose(x, y, hover, yaw, grip=open_),
                 self.pose(x, y, z_grasp, yaw),
                 self.grip(close),
                 self.pose(x, y, lift, yaw)]
        return self.job(steps, f"pick at {x},{y} z{z_grasp}")


if __name__ == "__main__":
    arm = Arm()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "state"
    if cmd == "state":
        a = arm.state(); print(a["mode"], a["deg"], a.get("fault"), a.get("gripper_opening"))
    elif cmd == "calib":
        z = float(sys.argv[2]) if len(sys.argv) > 2 else 40
        pts = [(200, 0), (260, 0), (200, 80), (200, -80), (150, 40), (280, 60)]
        print("on", arm.on())
        try:
            for i, (x, y) in enumerate(pts):
                r = arm.to(x, y, z, grip=0.0)
                time.sleep(0.4)
                grab(f"calib{i}")
                json.dump(r, open(f"{OUT}/calib{i}.json", "w"))
        finally:
            print("off", str(arm.off())[:300])
    elif cmd == "move":
        x, y, z = map(float, sys.argv[2:5]); print(arm.on()); arm.to(x, y, z)
    elif cmd == "off":
        print(arm.off())
