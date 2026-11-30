"""Figures for ACE-PRF-STD-002 Assurance and Audit Standard."""
from one_svg import Svg, BR, INK, SEQ, tint, FS, FSS


def three_lines():
    s = Svg(720)
    s.box(330, 20, 940, 90, "Board Audit Committee and Executive Leadership Team", "Approve the annual plan; oversee the three-year coverage map", INK["ink"], size=FS - 2, subsize=FSS - 4)
    cols = [("Line 1", "Operational controls and supervision", "Area Authorities, supervisors, system owners, Technical Authorities",
             "Daily permit, isolation and SCE checks; stop work when a control fails", "#2F6F8F"),
            ("Line 2", "Management-system conformance", "OMS Manager, Compliance & Assurance Manager, functional specialists",
             "Conformance assessments against OMS expectations; cross-site trends", BR["teal"]),
            ("Line 3", "Independent internal audit", "Head Internal Audit",
             "Tests governance, key controls and the reliability of lines 1 and 2", "#7A4FA0")]
    for i, (ln, t, who, what, c) in enumerate(cols):
        x = 20 + i * 530; y = 200
        s.rect(x, y, 500, 440, INK["panel"], stroke=INK["line"])
        s.rect(x, y, 500, 120, c); s.rect(x, y + 100, 500, 20, c, rx=0)
        s.text(x + 250, y + 50, ln, FS + 4, "#FFFFFF", 700); s.block(x + 250, y + 92, t, 460, FSS - 3, "#FFFFFF", 700)
        s.text(x + 30, y + 166, "WHO", FSS - 6, INK["ink3"], 700, "start"); s.block(x + 250, y + 220, who, 440, FSS - 3, INK["ink"])
        s.text(x + 30, y + 296, "WHAT", FSS - 6, INK["ink3"], 700, "start"); s.block(x + 250, y + 360, what, 440, FSS - 3, INK["ink"])
        s.arrow([(x + 250, y - 4), (x + 250, 116)], INK["ink3"], sw=3, head=9)
    s.text(800, 168, "reports and evidence", FSS - 5, INK["ink3"], 400)
    s.block(800, 690, "Each line challenges the one before it; none replaces it", 1200, FSS - 2, INK["ink2"], 700)
    return s


FIGS = [dict(name="three-lines", draw=three_lines, anchor=("2.1 Line 1", "before"),
             caption="The ACE three lines of assurance and who oversees them",
             alt="Three columns: Line 1 operational controls by Area Authorities and supervisors, Line 2 management-system conformance by the OMS and Compliance managers, Line 3 independent internal audit; all report to the Executive Leadership Team and Board Audit Committee.")]
