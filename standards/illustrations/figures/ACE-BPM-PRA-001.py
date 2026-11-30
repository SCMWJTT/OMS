"""Figures for ACE-BPM-PRA-001 Business Process Management Practice."""
from one_svg import Svg, BR, INK, SEQ, tint, FS, FSS

GOLD = "#D6A21E"


def thread():
    L = [("Mission, vision, values", "Why ACE exists", "Safe, reliable energy for Trinidad and Tobago"),
         ("Strategy and objectives", "What ACE will achieve", "OBJ-03: zero loss of containment from integrity failure"),
         ("Policy (Level 1)", "What ACE commits to", "ACE-LDR-POL-001 OMS Policy"),
         ("Standard or Practice (Level 2)", "What must be true", "ACE-AIM-STD-001 · ACE-AIM-PRA-001"),
         ("Process (Level 3)", "Who does what, in order", "ACE-AIM-PRS-001 Inspection Planning and Execution"),
         ("Procedure or plan (Level 4)", "Steps for one activity", "ACE-COW-PRC-002 Isolation and Reinstatement"),
         ("Task and record (Level 5)", "The evidence", "Inspection report in the CMMS")]
    s = Svg(860); y0, h, g = 30, 96, 18; xt = 640
    s.path(f"M {xt} {y0 + h / 2} L {xt} {y0 + 6 * (h + g) + h / 2}", stroke=GOLD, sw=12)
    for i, (t, q, ex) in enumerate(L):
        y = y0 + i * (h + g)
        c = INK["ink"] if i < 2 else SEQ[min(i - 2, 4)]
        s.box(20, y, 560, h, t, q, c, size=FSS, subsize=FSS - 6, align="start")
        s.circle(xt, y + h / 2, 20, GOLD, stroke="#FFFFFF", sw=5)
        s.rect(700, y + 10, 880, h - 20, tint(GOLD, 0.85), rx=10)
        s.block(1140, y + h / 2, ex, 840, FSS - 3, INK["ink"])
    s.text(1140, 840, "EXAMPLE ON THE THREAD", FSS - 6, INK["ink3"], 700)
    return s


FIGS = [dict(name="golden-thread", draw=thread, anchor=("Every L3 process shall name one governing Policy and one parent Standard or Practice", "after"),
             caption="The golden thread from mission to record, with an asset integrity example at each layer",
             alt="Seven layers joined by a gold line: mission, vision and values; strategy and objectives; policy; standard or practice; process; procedure or plan; task and record, with an example from asset integrity at each layer.")]
