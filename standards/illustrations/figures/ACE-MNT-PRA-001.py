"""Figures for ACE-MNT-PRA-001 Equipment Criticality and SCE Maintenance Practice."""
from one_svg import Svg, BR, INK, RK, SEQ, tint, FS, FSS


def hierarchy():
    s = Svg(680)
    lv = [("Site", "Pommerac A"), ("System", "Gas compression"), ("Functional location", "Compressor train 1"),
          ("Equipment", "Compressor K-101"), ("Maintainable component", "Dry gas seal")]
    for i, (t, e) in enumerate(lv):
        x = 40 + i * 50; y = 40 + i * 118
        s.box(x, y, 520, 92, t, "e.g. " + e, SEQ[i], size=FSS, subsize=FSS - 6, align="start")
        if i: s.path(f"M {x - 25} {y - 26} L {x - 25} {y + 46} L {x} {y + 46}", stroke=INK["ink3"], sw=3)
    s.block(400, 630, "One equipment ID used in the CMMS, registers and ONE (ISO 14224 aligned)", 720, FSS - 5, INK["ink2"], 700)
    cr = [("A", "High consequence, essential function, SCE or little redundancy", "Preventive and predictive tasks, functional tests, failure review", "#C8402F"),
          ("B", "Material production or asset consequence; manageable redundancy", "Preventive or condition monitoring; planned corrective work", "#E07A1F"),
          ("C", "Low, bounded consequence", "Run to failure only if justified and recorded", "#7D8D95")]
    s.text(1210, 40, "CRITICALITY SETS THE STRATEGY", FSS - 5, INK["ink3"], 700)
    for i, (k, basis, strat, c) in enumerate(cr):
        y = 70 + i * 185
        s.rect(840, y, 740, 165, INK["panel"], stroke=INK["line"])
        s.rect(840, y, 110, 165, c); s.text(895, y + 108, k, 72, "#FFFFFF", 700)
        s.block(1265, y + 50, basis, 580, FSS - 4, INK["ink"], 700)
        s.block(1265, y + 118, strat, 580, FSS - 5, INK["ink2"])
    s.arrow([(672, 322), (832, 322)], BR["accent"], sw=5, head=11)
    s.text(752, 304, "ranked", FSS - 5, INK["ink3"], 700)
    return s


FIGS = [dict(name="hierarchy-criticality", draw=hierarchy, anchor=("Every maintainable item shall have a unique equipment ID", "after"),
             caption="Equipment hierarchy and how the A, B or C criticality ranking sets the maintenance strategy",
             alt="Five-level hierarchy from site to maintainable component with an example from Pommerac A; each item is ranked A, B or C, and the ranking sets the maintenance strategy from predictive and functional testing for A to justified run to failure for C.")]
