"""Print at actual size. A4. No arm coordinates."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

out = Path(__file__).with_name("field-kit.pdf")
c = canvas.Canvas(str(out), pagesize=A4)
c.setTitle("Jibnip | Last Shot and Spoiler Arm")
ink = "#172c45"
teal = "#006d65"
soft = "#e1f5f1"
muted = "#475c70"
amber = "#ffcd4c"
red = "#bf4538"


def rect(x, y, w, h, bg, stroke=None, rad=0):
    c.setFillColor(HexColor(bg))
    c.setStrokeColor(HexColor(stroke or bg))
    c.roundRect(
        x * mm, y * mm, w * mm, h * mm, rad * mm, fill=1, stroke=int(bool(stroke))
    )


def line(x, y, u, v, col=ink, wt=0.6):
    c.setLineWidth(wt)
    c.setStrokeColor(HexColor(col))
    c.line(x * mm, y * mm, u * mm, v * mm)


def put(x, y, t, sz=10, b=False, col=ink, align="left"):
    c.setFont("Helvetica-Bold" if b else "Helvetica", sz)
    c.setFillColor(HexColor(col))
    {"center": c.drawCentredString, "right": c.drawRightString, "left": c.drawString}[
        align
    ](x * mm, y * mm, t)


def header(i, t, s):
    put(14, 279, "J I B N I P    /    FIELD TEST    0" + i, 10, True, teal)
    put(196, 279, "A4    /    100% SCALE", 9, True, muted, "right")
    put(14, 262, t, 29, True)
    put(14, 251, s, 11, False, muted)
    line(14, 244, 196, 244, ink, 1)


def footer():
    line(14, 20, 114, 20, ink, 1)
    for x in [14, 114]:
        line(x, 18, x, 22, ink, 1)
    put(196, 19, "Check this line measures 100 mm.", 10, False, muted, "right")
    c.showPage()


header(
    "1",
    "Last Shot",
    "One practice slide. One scoring slide. Closest cap center to the target wins.",
)
put(
    14,
    230,
    "01   Tape this flat. Mark one target inside the reachable range.",
    12,
    True,
)
put(
    14,
    222,
    "Use the same cap each time. Measure where its center stops. A human resets between shots.",
    10,
    False,
    muted,
)
rect(14, 133, 182, 78, "#f4f8f8", None, 3)
for i in range(141):
    pos = 45 + i
    for j, sgn in [(142, 1), (200, -1)]:
        a = 6 if i % 10 == 0 else 4 if i % 5 == 0 else 2
        line(
            pos,
            j,
            pos,
            j + sgn * a,
            teal if i % 10 == 0 else "#879f9b",
            1 if i % 10 == 0 else 0.38,
        )
    if not i % 10:
        put(pos, 203, str(i), 8, True, teal, "center")
        put(pos, 136, str(i), 8, True, teal, "center")
line(25, 171, 185, 171, "#bbcfcf")
c.setStrokeColor(HexColor(teal))
c.setLineWidth(1.1)
c.circle(45 * mm, 171 * mm, 16 * mm, fill=0)
put(45, 174, "START", 9, True, teal, "center")
line(42, 171, 48, 171, teal)
line(45, 168, 45, 174, teal)
put(45, 165, "32 mm", 8, False, teal, "center")
put(
    112,
    123,
    "Travel in millimeters from the starting center",
    9,
    False,
    muted,
    "center",
)
put(
    14,
    106,
    "02   Keep speed fixed. Try five short strokes and five longer ones.",
    12,
    True,
)
put(
    14,
    98,
    "Use the two landing ranges to choose a target. Reserve the shot below for a real attempt.",
    10,
    False,
    muted,
)
for k, label in enumerate(["Short", "Longer"]):
    y = 81 - k * 15
    put(14, y + 3, label, 10, True)
    for i in range(5):
        rect(43 + i * 31, y, 29, 11, "#ffffff", "#b8c9cd", 1)
        put(45 + i * 31, y + 7, str(i + 1), 7, False, muted)
for j, l in enumerate(["TARGET", "FIRST LANDING", "NEXT LANDING", "FINAL ERROR"]):
    x = 14 + j * 46
    put(x, 51, l, 9, True, teal)
    line(x, 38, x + 40, 38, muted)
footer()
header(
    "2",
    "Spoiler Arm",
    "Write three short lines. One gives away the ending. Let the robot find it.",
)
put(
    14,
    230,
    "Keep the text inside the dotted lines. Change the order between rounds.",
    11,
    True,
)
for i, letter in enumerate("ABC"):
    y = 179 - i * 48
    rect(14, y, 182, 37, "#f4f8f8", None, 2)
    put(24, y + 16, letter, 19, True, teal, "center")
    c.setDash(3, 3)
    rect(36, y + 7, 148, 23, "#ffffff", "#789390", 1)
    c.setDash()
put(14, 67, "Make the physical censor bar", 13, True)
put(
    14,
    58,
    "Cut a dark paper strip about 165 x 34 mm. Mount it on the wrist and check coverage at all three stops.",
    10,
    False,
    muted,
)
put(
    14,
    50,
    "Keep the projected feed hidden until the bar covers the answer. Use a fictional story.",
    10,
    False,
    muted,
)
put(
    14,
    37,
    "Try  /  The vault was locked.   /   Only Jo had a key.   /   Jo stole the diamond.",
    11,
    True,
    teal,
)
footer()
c.save()
