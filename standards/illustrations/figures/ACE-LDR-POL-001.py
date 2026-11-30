"""Figures for ACE-LDR-POL-001 OMS Policy."""
import math
from one_svg import Svg, BR, INK, EL, tint, wrap, FS, FSS

ELS = ["Commitment and accountability", "Policies, standards and objectives", "Organisation, resources and capability", "Stakeholders and customers",
       "Risk assessment and control", "Asset design and integrity", "Plans and procedures", "Execution of activities",
       "Monitoring, reporting and learning", "Assurance, review and improvement"]
VALUES = ["Safety above all", "Integrity in everything", "Care for people and places", "One team, one way", "Learn and improve"]


def seg(cx, cy, r0, r1, a0, a1):
    p = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a))
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p(r1, a0), p(r1, a1), p(r0, a1), p(r0, a0)
    large = 1 if a1 - a0 > math.pi else 0
    return f"M {x0:.1f} {y0:.1f} A {r1} {r1} 0 {large} 1 {x1:.1f} {y1:.1f} L {x2:.1f} {y2:.1f} A {r0} {r0} 0 {large} 0 {x3:.1f} {y3:.1f} Z"


def wheel():
    s = Svg(860); cx, cy = 800, 430; gap = 0.012
    for i, t in enumerate(ELS):
        a0 = -math.pi / 2 + i * 2 * math.pi / 10 + gap; a1 = a0 + 2 * math.pi / 10 - 2 * gap; am = (a0 + a1) / 2
        s.path(seg(cx, cy, 250, 380, a0, a1), fill=EL[str(i + 1)])
        s.text(cx + 315 * math.cos(am), cy + 315 * math.sin(am) + 14, str(i + 1), FS + 6, "#FFFFFF", 700)
        lx, ly = cx + 420 * math.cos(am), cy + 420 * math.sin(am)
        right = math.cos(am) > 0.05; left = math.cos(am) < -0.05
        ls = wrap(t, 300, FSS - 2)
        s.lines(lx + (0 if right or left else 0), ly - (len(ls) - 1) * 14 + 8, ls, FSS - 2, INK["ink"], 700 if False else 400,
                "start" if right else "end" if left else "middle")
    for i, v in enumerate(VALUES):
        a0 = -math.pi / 2 + i * 2 * math.pi / 5 + gap; a1 = a0 + 2 * math.pi / 5 - 2 * gap; am = (a0 + a1) / 2
        s.path(seg(cx, cy, 120, 240, a0, a1), fill=tint(BR["teal"], 0.78 - 0.08 * (i % 2)))
        ls = wrap(v, 130, FSS - 6, True)
        s.lines(cx + 180 * math.cos(am), cy + 180 * math.sin(am) - (len(ls) - 1) * 11 + 7, ls, FSS - 6, BR["teal"], 700)
    s.circle(cx, cy, 110, INK["ink"])
    s.text(cx, cy + 4, "ONE", 64, "#FFFFFF", 700)
    s.text(cx, cy + 46, "mission and vision", FSS - 7, tint(BR["accent"], 0.2), 700)
    return s


FIGS = [dict(name="one-framework", draw=wheel, anchor=("2 Our commitments", "before"),
             caption="ONE: the mission at the centre, the five ACE values around it and the ten OMS elements that carry them into the work",
             alt="Wheel diagram: ONE with the mission and vision at the centre; an inner ring of the five values (safety above all, integrity in everything, care for people and places, one team one way, learn and improve); an outer ring of the ten OMS elements, numbered 1 to 10 in their element colours.")]
