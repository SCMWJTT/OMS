"""Figures for ACE-BPM-PRA-003 Process Ownership and Continuous Improvement Practice."""
from one_svg import Svg, BR, INK, SEQ, tint, FS, FSS


def maturity():
    L = [("1", "Ad hoc", "Depends on individuals; no current PRS pair"), ("2", "Defined", "Approved PRS pair; owner appointed; roles clear"),
         ("3", "Managed", "KPIs measured; controls linked and tested; annual review"), ("4", "Measured", "KPIs stable within targets; trigger reviews work"),
         ("5", "Optimised", "Improvements proven by data; simulation tests changes")]
    s = Svg(660); w = 300; g = 10
    cols = ["#A8B5BB", "#2F7FB8", BR["teal"], "#2E9A78", BR["accent"]]
    for i, (n, t, d) in enumerate(L):
        x = 20 + i * (w + g); top = 480 - i * 85
        s.rect(x, top, w, 580 - top, cols[i], rx=12)
        s.text(x + 40, top + 56, n, 52, "#FFFFFF", 700, "start")
        s.text(x + 90, top + 50, t, FS - 2, "#FFFFFF", 700, "start")
        s.block(x + w / 2, top - 52, d, w - 20, FSS - 6, INK["ink"])
    s.line(20 + 2 * (w + g) - 5, 130, 20 + 2 * (w + g) - 5, 600, INK["ink3"], 3, "8 6")
    s.block(800, 630, "No process is rated above Level 2 until its KPIs have a full year of data", 1300, FSS - 4, INK["ink2"], 700)
    return s


FIGS = [dict(name="process-maturity", draw=maturity, anchor=("A process shall not be assessed above Level 2 unless", "after"),
             caption="The five levels of process maturity and the evidence that marks each step up",
             alt="Five rising steps: 1 Ad hoc, 2 Defined, 3 Managed, 4 Measured, 5 Optimised, with the evidence for each; a line after Level 2 marks that a full year of KPI data is needed to go higher.")]
