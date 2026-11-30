"""Figures for ACE-RSK-PRA-001 Controls and Barrier Linkage Practice."""
import math
from one_svg import Svg, BR, INK, EL, SEQ, tint, wrap, FS, FSS


def hinge():
    spokes = [("Risk and threat", "Risk Register (RSK-REG-001)", EL["5"]), ("Bow-tie barrier", "Bow-tie library", "#C8402F"),
              ("Requiring document section", "RiskControl paragraph with Control ID", BR["teal"]), ("Process step", "Process file step (PRS#Snn)", "#2E9A78"),
              ("Owner", "Controls Register; ACE people list", "#3D4FA1"), ("Equipment or SCE", "SCE and asset registers", "#7A4FA0"),
              ("Evidence", "CMMS, ONE, logs", "#6E9A2E")]
    s = Svg(700); cx, cy = 800, 400
    pos = [(800, 72), (1330, 220), (1330, 400), (1330, 580), (270, 580), (270, 400), (270, 220)]
    for (t, src, c), (x, y) in zip(spokes, pos):
        s.line(cx, cy, x, y, tint(c, 0.4), 6)
        s.rect(x - 230, y - 62, 460, 124, INK["panel"], stroke=c, sw=4)
        s.rect(x - 230, y - 62, 14, 124, c, rx=4)
        s.block(x + 6, y - 20, t, 420, FSS - 1, INK["ink"], 700)
        s.block(x + 6, y + 28, src, 420, FSS - 7, INK["ink2"])
    s.circle(cx, cy, 130, INK["ink"])
    s.block(cx, cy - 18, "Control", 220, FS + 4, "#FFFFFF", 700)
    s.block(cx, cy + 30, "C-xxx-nnn", 220, FSS - 4, tint(BR["accent"], 0.2), 700)
    return s


FIGS = [dict(name="control-hinge", draw=hinge, anchor=("Every control in the Controls Register shall have all seven links", "after"),
             caption="The control as the hinge: the seven links every control in the Controls Register carries",
             alt="A control at the centre linked to seven things: the risk and threat, the bow-tie barrier, the requiring document section, the process step, the owner, the equipment or safety-critical element, and the evidence, each with the register or source where the link is kept.")]
