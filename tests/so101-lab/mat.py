"""Print two sheets at actual size for the chosen pitch. No arm coordinates."""

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

out = Path(__file__).with_name("practice-mats.pdf")
c = canvas.Canvas(str(out), pagesize=A4)
c.setTitle("Jibnip | Two-row practice mats and score sheet")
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


def scale(y):
    line(25, y, 125, y)
    for j in range(11):
        line(25 + 10 * j, y - 1, 25 + 10 * j, y + (2 if j % 5 else 4))
    put(130, y - 1, "Check 100 mm", 9, True, muted)


def arrow(x, y, dx, dy, color):
    line(x, y, x + dx, y + dy, color, 1.4)
    for side in [-1, 1]:
        line(
            x + dx,
            y + dy,
            x + dx - dx * 0.12 + side * dy * 0.1,
            y + dy - dy * 0.12 - side * dx * 0.1,
            color,
            1.4,
        )


for space in [55, 50, 45]:
    for page in [0, 1]:
        left = page == 0
        seam = 200 if left else 10
        put(19, 278, "Jibnip’s Last Stand" if left else "The two targets", 17, True)
        put(
            190,
            278,
            f"{space} mm    /    " + ("1 of 2" if left else "2 of 2"),
            11,
            True,
            teal,
            "right",
        )
        c.setDash(4, 3)
        line(seam, 9, seam, 287, muted, 0.65)
        c.setDash()
        for y in [30, 148.5, 267]:
            line(seam - 3, y, seam + 3, y)
            line(seam, y - 3, seam, y + 3)
        for yi, y in enumerate([238.5, 58.5]):
            lane = ["A", "B"][yi]
            rect(15, y - 17, 180, 34, soft if not yi else "#edf2f6", rad=2)
            put(20, y + 22, "Row " + lane, 12, True, teal if not yi else ink)
            put(
                191,
                y + 22,
                "Start at 1" if left else "Keep one red end standing",
                9,
                False,
                muted,
                "right",
            )
            xs = (
                [187 - (3 - i) * space for i in range(4)]
                if left
                else [space * (i + 1) - 3 for i in range(3)]
            )
            for j, x in enumerate(xs):
                k = j + 1 if left else j + 5
                color = red if k == 7 else ink
                rect(
                    x - 7.5,
                    y - 12.5,
                    15,
                    25,
                    amber if k == 3 else ("#ffd7ce" if k == 7 else "#ffffff"),
                    color,
                )
                put(x, y - 1.6, str(k), 13, True, color, "center")
                for sign in [1, -1]:
                    line(x, y + sign * 12.5, x, y + sign * 16, color)
                    line(x + sign * 7.5, y, x + sign * 11, y, color)
                if j + 1 < len(xs):
                    arrow(x + 14, y, xs[j + 1] - x - 28, 0, teal)
                if k == 3:
                    arrow(
                        x, y + (-39 if yi == 0 else 39), 0, 19 if yi == 0 else -19, teal
                    )
        if left:
            put(20, 176, "One push to open a gap", 16, True)
            put(
                20,
                166,
                "Stand each block on its smallest face. Align the long edge of its",
                10,
            )
            put(
                20,
                160,
                "footprint across the row. Centre the pieces on the numbered marks.",
                10,
            )
            put(
                20,
                149,
                "The yellow stations mark the two possible interventions.",
                10,
                True,
                teal,
            )
            put(
                20,
                138,
                "Use a ruler to verify the spacing. The outlines assume a 15 by 25 mm",
                10,
            )
            put(
                20,
                132,
                "footprint. If your pieces differ, keep the centres on the cross marks.",
                10,
            )
            put(
                20,
                121,
                "The two rows are 180 mm apart. Set the arm origin on your actual table.",
                10,
            )
        else:
            put(20, 176, "Test by hand first", 16, True)
            put(
                20,
                166,
                "Pair the two pages with matching spacing. Cut both dotted edges.",
                10,
            )
            put(
                20,
                160,
                "Butt the cut edges together, match the crosses, then tape underneath.",
                10,
            )
            put(
                20,
                149,
                "Both complete rows should fall. A row missing block 3 should stop.",
                10,
                True,
                teal,
            )
            put(
                20,
                138,
                "Keep the drawings beyond the fall path. Only start the cascades after",
                10,
            )
            put(
                20,
                132,
                "the arm is parked, motion is locked out and the operator calls clear.",
                10,
            )
            put(
                20,
                121,
                "If a row stalls, try closer spacing. If it jumps the gap, try wider spacing.",
                10,
            )
        put(20, 25, "Print at actual size on A4. Turn off Fit to page.", 9.5, True)
        scale(15)
        c.showPage()
put(17, 277, "Jibnip  /  Ten real attempts", 19, True)
put(
    17,
    265,
    "Use fresh drawings and alternate which side must survive. Record the misses too.",
    10,
)
put(
    17,
    254,
    "Block L x W x T  _____________________      Spacing  ________      Table  _______________",
    10,
)
put(
    17,
    245,
    "Arm / jaw  __________________________      Camera  ______________________________",
    10,
)
for x, title in zip(
    [17, 28, 50, 73, 96, 119, 145, 164],
    ["Run", "Save", "Swap?", "Plan", "Gap", "Result", "Time", "Note"],
):
    put(x, 229, title, 9, True, teal)
for j in range(10):
    y = 216 - j * 13
    line(16, y - 4, 194, y - 4, "#8ea1ad")
    put(17, y, str(j + 1))
    put(29, y, "ABBAABABBA"[j], 10, True)
    put(50, y, "Yes" if j in (2, 3, 6, 9) else "No")
put(17, 78, "Plan   Correct final lane after the last observation", 10, True)
put(17, 69, "Gap    Only the intended third block moved out of the row", 10, True)
put(
    17,
    60,
    "Result   Protected end stands, other row falls, camera verdict is correct",
    10,
    True,
)
put(
    17,
    45,
    "Count one success only when all three checks pass on the first attempt.",
    10,
)
put(
    17,
    34,
    "Complete runs   _____ / 10       Changes handled   _____ / 4       Median time   _________",
    11,
    True,
    teal,
)
put(
    17,
    18,
    "Stop for any unexpected motion. Recheck alignment after moving the table or camera.",
    9,
    False,
    muted,
)
c.showPage()
c.save()
