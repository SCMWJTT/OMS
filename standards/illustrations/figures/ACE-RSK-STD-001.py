"""Figures for ACE-RSK-STD-001 Risk Management Standard."""
import math
from one_svg import Svg, BR, INK, RK, SEQ, tint, text_fg, FS, FSS

MATRIX = {"E": ["M", "H", "H", "VH", "VH"], "D": ["M", "M", "H", "H", "VH"], "C": ["L", "M", "M", "H", "H"],
          "B": ["L", "L", "M", "M", "H"], "A": ["L", "L", "L", "M", "M"]}
FILL = {"L": RK["low"], "M": RK["medium"], "H": RK["high"], "VH": RK["very_high"]}
NAME = {"L": "Low", "M": "Medium", "H": "High", "VH": "Very High"}


def matrix():
    s = Svg(740); x0, y0, cw, ch = 330, 70, 150, 116
    lik = [("E", "Expected"), ("D", "Likely"), ("C", "Possible"), ("B", "Unlikely"), ("A", "Rare")]
    con = ["1 Minor", "2 Moderate", "3 Serious", "4 Major", "5 Catastrophic"]
    s.text(x0 + 2.5 * cw, 40, "CONSEQUENCE (most severe credible domain)", FSS - 2, INK["ink3"], 700)
    for r, (k, lab) in enumerate(lik):
        y = y0 + r * ch
        s.text(x0 - 20, y + ch / 2 - 4, f"{k}", FS + 2, INK["ink"], 700, "end")
        s.text(x0 - 20, y + ch / 2 + 28, lab, FSS - 3, INK["ink2"], 400, "end")
        for c in range(5):
            v = MATRIX[k][c]; s.rect(x0 + c * cw + 3, y + 3, cw - 6, ch - 6, FILL[v], rx=8)
            s.text(x0 + c * cw + cw / 2, y + ch / 2 + 9, NAME[v], FSS - 1, INK["ink"], 700 if v in ("H", "VH") else 400)
    for c, lab in enumerate(con):
        s.block(x0 + c * cw + cw / 2, y0 + 5 * ch + 34, lab, cw - 10, FSS - 3, INK["ink2"], 700)
    s.raw(f'<text x="70" y="{y0 + 2.5 * ch}" font-family="Segoe UI, DejaVu Sans, Arial, sans-serif" font-size="{FSS - 2}" font-weight="700" fill="{INK["ink3"]}" text-anchor="middle" transform="rotate(-90 70 {y0 + 2.5 * ch})">LIKELIHOOD</text>')
    # acceptance authority
    ax = 1140; s.text(ax, 40, "WHO MAY ACCEPT IT (§5.1)", FSS - 2, INK["ink3"], 700, "start")
    acc = [("VH", "Chief Executive Officer (L1)", "Exceptional recovery only; normal activity stops"),
           ("H", "Relevant Vice President (L2)", "TA endorsement where barriers affected; ALARP case"),
           ("M", "Function Manager or Area Authority (L3)", "Safeguards, control owner and action dates"),
           ("L", "Accountable Supervisor or L4 Lead", "Task controls verified and recorded")]
    for i, (v, who, cond) in enumerate(acc):
        y = y0 + i * 145
        s.rect(ax, y, 440, 130, tint(FILL[v], 0.55), stroke=FILL[v], sw=3)
        s.rect(ax, y, 16, 130, FILL[v], rx=4)
        s.block(ax + 228, y + 40, who, 400, FSS - 2, INK["ink"], 700)
        s.block(ax + 228, y + 92, cond, 400, FSS - 5, INK["ink2"])
    return s


def process():
    steps = ["Set the decision, owner and boundary", "Identify hazards and causes in all operating states", "Describe consequences by domain",
             "List barriers; separate proven from assumed", "Rate on the ACE matrix", "Add controls; test tolerable and ALARP; assign acceptance",
             "Record actions, owners and approval", "Verify and reassess when conditions change"]
    s = Svg(900); cx, cy, rr = 800, 450, 300
    s.circle(cx, cy, rr, "none", stroke=INK["line"], sw=10)
    for i, t in enumerate(steps):
        a = -math.pi / 2 + i * 2 * math.pi / len(steps)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        col = SEQ[i % len(SEQ)]
        s.num(x, y, str(i + 1), col, r=34)
        right = math.cos(a) > 0.2; left = math.cos(a) < -0.2
        tx = x + (60 if right else -60 if left else 0); anchor = "start" if right else "end" if left else "middle"
        ty = y + (-70 if math.sin(a) < -0.9 else 70 if math.sin(a) > 0.9 else 0)
        from one_svg import wrap
        ls = wrap(t, 380 if (right or left) else 520, FSS - 1)
        s.lines(tx, ty - (len(ls) - 1) * 16 + 9, ls, FSS - 1, INK["ink"], 400, anchor)
    s.circle(cx, cy, 150, BR["teal"])
    s.block(cx, cy - 20, "Risk owner", 240, FS, "#FFFFFF", 700)
    s.block(cx, cy + 30, "reopens on any change", 240, FSS - 4, "#FFFFFF")
    return s


FIGS = [
    dict(name="risk-process", draw=process, anchor=("8. Verify implementation and periodically reassess", "after"),
         caption="The ACE risk management process as a repeating cycle owned by the risk owner",
         alt="Eight steps arranged in a circle: set decision and boundary; identify hazards; describe consequences; list barriers; rate on the matrix; add controls and decide acceptance; record; verify and reassess."),
    dict(name="risk-matrix", draw=matrix, anchor=("This is the controlling ACE matrix", "after"),
         caption="ACE Risk Matrix with the minimum authority that may accept each rating",
         alt="Five by five matrix of likelihood A Rare to E Expected against consequence 1 Minor to 5 Catastrophic, giving Low, Medium, High or Very High, with acceptance authorities: Low by L4 lead, Medium by L3 manager, High by Vice President, Very High by the CEO for exceptional recovery only."),
]
