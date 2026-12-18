"""Generate the Jibnip README banner: an animated vector SO-101-style arm doing a pick and place.

usage: python3 banner.py OUT.svg            -> animated banner
       python3 banner.py OUT.svg <t 0..1>   -> static pose at time t (for checking)
"""
import math, sys

W, H = 768, 200
GROUND = 178
BX = 322                      # base x
SH = (BX, GROUND - 46)        # shoulder joint (absolute)
L1, L2 = 84, 100              # upper arm, forearm
CUBE = 24
FING_TIP = 54                 # wrist origin -> fingertip
CUBE_C = FING_TIP - CUBE / 2 - 2  # cube centre in gripper frame

PICK_X = 414
PAD_X, PAD_TOP = 474, GROUND - 30


def ik(wx, wy):
    """Wrist target (absolute) -> (shoulder, elbow, wrist) angles in degrees, elbow-up."""
    dx, dy = wx - SH[0], wy - SH[1]
    d = math.hypot(dx, dy)
    assert d < L1 + L2 - 1, (wx, wy, d)
    # upper arm direction u = (sin s, -cos s); forearm direction f = (cos t, sin t)
    best = None
    for s10 in range(-900, 900):
        s = math.radians(s10 / 10)
        ex, ey = SH[0] + L1 * math.sin(s), SH[1] - L1 * math.cos(s)
        rx, ry = wx - ex, wy - ey
        err = abs(math.hypot(rx, ry) - L2)
        if best is None or err < best[0]:
            t = math.atan2(ry, rx)
            best = (err, s, t)
    _, s, t = best
    sd, td = math.degrees(s), math.degrees(t)
    return sd, td - sd, -td   # wrist keeps gripper vertical: s+e+w = 0


pick_wrist = (PICK_X, GROUND - CUBE / 2 - CUBE_C)
place_wrist = (PAD_X, PAD_TOP - CUBE / 2 - CUBE_C)
up = 34
P = {
    "rest": (-10.0, 14.0, -4.0),
    "abovePick": ik(pick_wrist[0], pick_wrist[1] - up),
    "pick": ik(*pick_wrist),
    "lift": ik(pick_wrist[0] - 6, pick_wrist[1] - up - 8),
    "abovePlace": ik(place_wrist[0], place_wrist[1] - up),
    "place": ik(*place_wrist),
    "leave": ik(place_wrist[0] - 4, place_wrist[1] - up),
}
OPEN, SHUT = 19, CUBE / 2 + 1
# (time, pose, jaw)
TL = [
    (0.00, "rest", OPEN), (0.10, "rest", OPEN), (0.22, "abovePick", OPEN),
    (0.30, "pick", OPEN), (0.35, "pick", SHUT), (0.45, "lift", SHUT),
    (0.58, "abovePlace", SHUT), (0.66, "place", SHUT), (0.71, "place", OPEN),
    (0.80, "leave", OPEN), (0.92, "rest", OPEN),
]
MOTION = 0.72                     # share of the cycle spent moving; the rest is the speech pause
TL = [(t * MOTION, p, j) for t, p, j in TL] + [(1.00, "rest", OPEN)]
CYCLE_S = 12
DUR = f"{CYCLE_S}s"
T_GRAB, T_DROP = 0.35 * MOTION, 0.71 * MOTION

# One quip per cycle, one bubble at a time; all eight play over len(QUIPS) cycles.
QUIPS = [
    ["I think, therefore I pick."],
    ["That was within tolerance."],
    ["If it fits, it ships."],
    ["Give me a goal and", "watch me grow."],
    ["Slow is smooth.", "Smooth is reproducible."],
    ["Step 1 of 47:", "approach the cube."],
    ["Every collision is a", "learning opportunity."],
    ["I saw the logs.", "I have concerns."],
]
TALK_FROM, TALK_TO = T_DROP + 0.03, 0.975   # within each cycle
# Start the timeline mid-cycle so the first quip is already on screen when the README loads.
BEGIN = f"-{TALK_FROM * CYCLE_S + 0.2:.2f}s"

INK = "#1b2436"
YEL, YEL_D, YEL_L = "#ffcf3f", "#f0a91c", "#ffe58a"
SERVO, SERVO_D = "#2b3446", "#11161f"
BASE, BASE_D = "#5a6b82", "#3c4a5e"
TEAL, TEAL_D, TEAL_L = "#22d3bb", "#139e8c", "#8cf3e4"


def interp(t, idx):
    for (t0, p0, j0), (t1, p1, j1) in zip(TL, TL[1:]):
        if t0 <= t <= t1:
            a = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            a = a * a * (3 - 2 * a)
            v0 = P[p0][idx] if idx < 3 else j0
            v1 = P[p1][idx] if idx < 3 else j1
            return v0 + (v1 - v0) * a
    return TL[-1][2] if idx == 3 else P["rest"][idx]


STATIC_T = float(sys.argv[2]) if len(sys.argv) > 2 else None
KT = ";".join(f"{t:.3f}" for t, _, _ in TL)
SPL = ";".join(["0.45 0 0.55 1"] * (len(TL) - 1))


def rot(idx):
    if STATIC_T is not None:
        return f' transform="rotate({interp(STATIC_T, idx):.2f})"', ""
    vals = ";".join(f"{P[p][idx]:.2f}" for _, p, _ in TL)
    return "", (f'<animateTransform attributeName="transform" type="rotate" values="{vals}" '
                f'keyTimes="{KT}" calcMode="spline" keySplines="{SPL}" dur="{DUR}" begin="{BEGIN}" repeatCount="indefinite"/>')


def jaw(sign):
    if STATIC_T is not None:
        return f' transform="translate({sign * interp(STATIC_T, 3):.2f} 0)"', ""
    vals = ";".join(f"{sign * j:.2f} 0" for _, _, j in TL)
    return "", (f'<animateTransform attributeName="transform" type="translate" values="{vals}" '
                f'keyTimes="{KT}" calcMode="spline" keySplines="{SPL}" dur="{DUR}" begin="{BEGIN}" repeatCount="indefinite"/>')


def vis(on_ranges):
    """opacity 1 inside any [a,b) range, else 0."""
    if STATIC_T is not None:
        return f' opacity="{1 if any(a <= STATIC_T < b for a, b in on_ranges) else 0}"', ""
    pts = sorted({0.0, 1.0, *[min(x, 1.0) for r in on_ranges for x in r]})
    vals = ["1" if any(a <= p < b for a, b in on_ranges) else "0" for p in pts]
    return "", (f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(f"{p:.3f}" for p in pts)}" '
                f'calcMode="discrete" dur="{DUR}" begin="{BEGIN}" repeatCount="indefinite"/>')


def cube(cx, cy, extra=""):
    s, h = CUBE, CUBE / 2
    return f'''<g transform="translate({cx:.2f} {cy:.2f})"{extra}>
      <rect x="{-h}" y="{-h}" width="{s}" height="{s}" rx="4" fill="url(#cube)" stroke="{INK}" stroke-width="2.5"/>
      <path d="M{-h+5} {-h+4} h{s-12}" stroke="{TEAL_L}" stroke-width="2.5" stroke-linecap="round"/>
      <text x="0" y="5" text-anchor="middle" font-family="ui-rounded, 'SF Pro Rounded', system-ui, sans-serif" font-weight="800" font-size="13" fill="{INK}" opacity=".55">AI</text>
    </g>'''


def servo(r=13, screws=True):
    sc = "".join(f'<circle cx="{r*0.55*math.cos(a):.1f}" cy="{r*0.55*math.sin(a):.1f}" r="1.4" fill="{SERVO_D}"/>'
                 for a in (0.8, 2.4, 3.9, 5.5)) if screws else ""
    return (f'<circle r="{r}" fill="{SERVO}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle r="{r*0.55}" fill="#3a465c"/>{sc}<circle r="2.6" fill="#8796ad"/>')


def link(length, horizontal=False):
    w = 26
    if horizontal:
        return (f'<rect x="-6" y="{-w/2}" width="{length+12}" height="{w}" rx="{w/2}" fill="url(#yelH)" stroke="{INK}" stroke-width="2.5"/>'
                f'<path d="M8 {-w/2+5} H{length-8}" stroke="{YEL_L}" stroke-width="3" stroke-linecap="round" opacity=".9"/>'
                f'<rect x="{length*0.32:.0f}" y="-4" width="{length*0.36:.0f}" height="8" rx="4" fill="{YEL_D}" opacity=".55"/>')
    return (f'<rect x="{-w/2}" y="{-length-6}" width="{w}" height="{length+12}" rx="{w/2}" fill="url(#yelV)" stroke="{INK}" stroke-width="2.5"/>'
            f'<path d="M{-w/2+5} {-length+8} V-8" stroke="{YEL_L}" stroke-width="3" stroke-linecap="round" opacity=".9"/>'
            f'<rect x="-4" y="{-length*0.68:.0f}" width="8" height="{length*0.36:.0f}" rx="4" fill="{YEL_D}" opacity=".55"/>')


def finger(sign):
    tr, anim = jaw(sign)
    x0 = 0 if sign > 0 else -7
    return f'''<g{tr}>{anim}
        <path d="M{x0} 18 h7 v{FING_TIP-24} q0 6 {-3*sign if sign<0 else -3} 6 h-1 q-3 0 -3 -6 z" transform="translate(0 0)" fill="{SERVO}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
        <path d="M{x0 + (5 if sign > 0 else 2)} 24 v{FING_TIP-34}" stroke="#4b5871" stroke-width="2" stroke-linecap="round"/>
      </g>'''


s_tr, s_anim = rot(0)
e_tr, e_anim = rot(1)
w_tr, w_anim = rot(2)

held_tr, held_anim = vis([(T_GRAB, T_DROP)])
table_tr, table_anim = vis([(0.0, T_GRAB), (0.985, 1.01)])
placed_tr, placed_anim = vis([(T_DROP, 0.985)])
spark_tr, spark_anim = vis([(T_DROP + 0.01, T_DROP + 0.12)])

# pupil looks: at viewer -> pick -> place -> viewer
if STATIC_T is None:
    look = (f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 0;3.5 2.5;3.5 2.5;5 0;5 0;-5 -3;-5 -3;0 0" '
            f'keyTimes="0;0.08;0.15;0.30;0.40;0.52;0.58;0.94;1" '
            f'dur="{DUR}" begin="{BEGIN}" repeatCount="indefinite"/>')
    blink = (f'<animateTransform attributeName="transform" type="scale" values="1 0;1 0;1 1;1 0;1 0;1 1;1 0;1 0" '
             f'keyTimes="0;0.06;0.07;0.08;0.85;0.86;0.87;1" dur="{DUR}" begin="{BEGIN}" repeatCount="indefinite"/>')
    look_tr = blink_tr = ""
else:
    look, blink = "", ""
    look_tr, blink_tr = ' transform="translate(3 1)"', ' transform="scale(1 0)"'


def bubbles():
    """Speech bubbles left of the arm, tail pointing at the eye. One visible per cycle."""
    n, total = len(QUIPS), f"{CYCLE_S * len(QUIPS)}s"
    out = []
    for i, lines in enumerate(QUIPS):
        h = 22 + 22 * len(lines)
        y0 = 104 - h
        txt = "".join(f'<text x="158" y="{y0 + 30 + 22 * k}" text-anchor="middle">{line}</text>'
                      for k, line in enumerate(lines))
        if STATIC_T is not None:
            op = ' opacity="1"' if (i == 0 and TALK_FROM <= STATIC_T < TALK_TO) else ' opacity="0"'
            anim = ""
        else:
            a, b = (i + TALK_FROM) / n, (i + TALK_TO) / n
            f = 0.15 / (CYCLE_S * n)   # ~150 ms fade
            kt = [0, a, a + f, b - f, b, 1]
            vals = [0, 0, 1, 1, 0, 0]
            op = ' opacity="0"'
            anim = (f'<animate attributeName="opacity" values="{";".join(map(str, vals))}" '
                    f'keyTimes="{";".join(f"{k:.5f}" for k in kt)}" dur="{total}" begin="{BEGIN}" repeatCount="indefinite"/>')
        out.append(f'''<g{op}>{anim}
      <path d="M56 {y0} H260 Q276 {y0} 276 {y0 + 16} V88 Q276 104 260 104 H258 L300 122 L236 104 H56 Q40 104 40 88 V{y0 + 16} Q40 {y0} 56 {y0} Z" fill="#ffffff" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
      <g font-family="ui-rounded, 'SF Pro Rounded', 'Nunito', system-ui, sans-serif" font-weight="700" font-size="16" fill="{INK}">{txt}</g>
    </g>''')
    return "\n    ".join(out)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Jibnip, a yellow robot arm with one big eye, picks up a teal cube, places it on a pad, then says one of eight quips in a speech bubble. The quip changes every cycle.">
  <title>Jibnip picks, places, and has thoughts about it</title>
  <defs>
    <linearGradient id="yelV" x1="0" x2="1"><stop offset="0" stop-color="{YEL_L}"/><stop offset=".45" stop-color="{YEL}"/><stop offset="1" stop-color="{YEL_D}"/></linearGradient>
    <linearGradient id="yelH" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{YEL_L}"/><stop offset=".45" stop-color="{YEL}"/><stop offset="1" stop-color="{YEL_D}"/></linearGradient>
    <linearGradient id="cube" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="{TEAL_L}"/><stop offset=".35" stop-color="{TEAL}"/><stop offset="1" stop-color="{TEAL_D}"/></linearGradient>
    <linearGradient id="base" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#7b8ca3"/><stop offset="1" stop-color="{BASE_D}"/></linearGradient>
    <radialGradient id="eye" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e6ecf5"/></radialGradient>
    <filter id="halo" x="-10%" y="-10%" width="120%" height="120%">
      <feMorphology in="SourceAlpha" operator="dilate" radius="2.2" result="d"/>
      <feFlood flood-color="#ffffff" flood-opacity=".9"/>
      <feComposite in2="d" operator="in" result="o"/>
      <feMerge><feMergeNode in="o"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <g filter="url(#halo)">
    <!-- ground shadow + target pad -->
    <ellipse cx="{BX}" cy="{GROUND+1}" rx="58" ry="5" fill="{INK}" opacity=".18"/>
    <g transform="translate({PAD_X} {PAD_TOP})">
      <rect x="-24" y="0" width="48" height="{GROUND-PAD_TOP}" rx="5" fill="url(#base)" stroke="{INK}" stroke-width="2.5"/>
      <rect x="-18" y="-3" width="36" height="6" rx="3" fill="{TEAL}" stroke="{INK}" stroke-width="2"/>
      <path d="M-14 10 l6 6 M-2 10 l6 6 M10 10 l4 4" stroke="#8796ad" stroke-width="2" stroke-linecap="round"/>
    </g>

    {cube(PICK_X, GROUND - CUBE/2, table_tr).replace(">", ">" + table_anim, 1)}
    {cube(PAD_X, PAD_TOP - CUBE/2, placed_tr).replace(">", ">" + placed_anim, 1)}

    <!-- sparkle on drop -->
    <g transform="translate({PAD_X} {PAD_TOP - CUBE/2})"{spark_tr} stroke="{YEL_D}" stroke-width="3" stroke-linecap="round">{spark_anim}
      <path d="M-21 -5 l-8 -4 M-22 4 l-9 2 M21 -5 l8 -4 M22 4 l9 2"/>
    </g>

    <!-- speech bubbles: one quip per cycle -->
    {bubbles()}

    <!-- base -->
    <g transform="translate({BX} {GROUND})">
      <rect x="-52" y="-12" width="104" height="12" rx="4" fill="url(#base)" stroke="{INK}" stroke-width="2.5"/>
      <circle cx="-40" cy="-6" r="2" fill="{BASE_D}"/><circle cx="40" cy="-6" r="2" fill="{BASE_D}"/>
      <path d="M-34 -12 q0 -30 34 -34 q34 4 34 34 z" fill="url(#yelV)" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
      <path d="M-24 -18 q2 -18 18 -22" stroke="{YEL_L}" stroke-width="3" fill="none" stroke-linecap="round"/>
      <!-- cable -->
      <path d="M30 -16 q30 4 22 -40" stroke="{SERVO}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>
    </g>

    <!-- arm chain -->
    <g transform="translate({SH[0]} {SH[1]})">
      <g{s_tr}>{s_anim}
        {link(L1)}
        <g transform="translate(0 {-L1})">
          <g{e_tr}>{e_anim}
            {link(L2, horizontal=True)}
            <g transform="translate({L2} 0)">
              <g{w_tr}>{w_anim}
                <rect x="-15" y="-4" width="30" height="22" rx="6" fill="url(#yelH)" stroke="{INK}" stroke-width="2.5"/>
                <rect x="-20" y="14" width="40" height="8" rx="3" fill="{SERVO}" stroke="{INK}" stroke-width="2.5"/>
                {cube(0, CUBE_C, held_tr).replace(">", ">" + held_anim, 1)}
                {finger(-1)}
                {finger(1)}
              </g>
              {servo(11)}
            </g>
          </g>
          {servo(12)}
        </g>
      </g>
      <!-- shoulder servo is the eye -->
      <circle r="19" fill="{SERVO}" stroke="{INK}" stroke-width="2.5"/>
      <circle r="15" fill="url(#eye)" stroke="{INK}" stroke-width="1.5"/>
      <g{look_tr}>{look}
        <circle r="7.5" fill="{INK}"/><circle cx="2.6" cy="-2.8" r="2.4" fill="#fff"/>
      </g>
      <g{blink_tr}>{blink}
        <circle r="15.5" fill="{SERVO}"/>
        <path d="M-13 0 q13 5 26 0" stroke="#8796ad" stroke-width="2" fill="none" stroke-linecap="round"/>
      </g>
    </g>
  </g>
</svg>
'''
open(sys.argv[1], "w").write(svg)
print({k: tuple(round(x, 1) for x in v) for k, v in P.items()})
