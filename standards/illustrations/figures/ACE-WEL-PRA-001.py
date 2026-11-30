"""Figures for ACE-WEL-PRA-001 Well Barriers and Well Handover Practice."""
from one_svg import Svg, BR, INK, ST, tint, FS, FSS

PRI, SEC = "#2F7FB8", "#C8402F"


def schematic():
    s = Svg(900); cx = 420; top = 150; bot = 860
    # formation background
    s.rect(120, top + 40, 600, bot - top - 40, "#F3EEE4", rx=0)
    # tree
    s.rect(cx - 70, 30, 140, 40, "#57656C", rx=6); s.rect(cx - 30, 70, 60, 50, SEC, rx=4); s.rect(cx - 110, 82, 80, 26, "#57656C", rx=4)
    s.rect(cx - 90, 120, 180, 30, "#57656C", rx=4)  # wellhead / hanger
    def string(half, depth, col, w=6):
        s.rect(cx - half - w, top, w, depth - top, col, rx=0); s.rect(cx + half, top, w, depth - top, col, rx=0)
    string(150, 330, "#8A8A8A", 10)            # conductor
    string(115, 520, "#7D8D95", 8)             # surface casing
    s.rect(cx - 135, top, 20, 370, tint("#A8A08C", 0.3), rx=0); s.rect(cx + 121, top, 20, 370, tint("#A8A08C", 0.3), rx=0)
    string(80, 820, "#7D8D95", 8)              # production casing
    s.rect(cx - 104, 600, 16, 220, "#CFC6B0", rx=0); s.rect(cx + 94, 600, 16, 220, "#CFC6B0", rx=0)  # cement
    string(22, 760, "#57656C", 6)              # tubing
    s.rect(cx - 80, 700, 160, 24, "#3E4A50", rx=4)  # packer
    s.rect(cx - 30, 300, 60, 24, "#3E4A50", rx=4)   # SCSSV
    for y in range(780, 830, 14): s.line(cx - 70, y, cx - 60, y + 8, INK["ink"], 3); s.line(cx + 60, y, cx + 70, y + 8, INK["ink"], 3)
    # primary envelope (blue): tubing below SCSSV, packer, casing below packer, cement
    s.path(f"M {cx - 36} 296 L {cx - 36} 696 L {cx - 96} 696 L {cx - 96} 840 L {cx + 96} 840 L {cx + 96} 696 L {cx + 36} 696 L {cx + 36} 296 Z", stroke=PRI, sw=6, dash="16 8")
    # secondary envelope (red): casing above packer, wellhead, hanger, tree master valve
    s.path(f"M {cx - 98} 690 L {cx - 98} 150 L {cx - 96} 116 L {cx - 40} 116 L {cx - 40} 66 L {cx + 40} 66 L {cx + 40} 116 L {cx + 96} 116 L {cx + 98} 150 L {cx + 98} 690", stroke=SEC, sw=6, dash="4 8")
    # legend
    pri = ["Production packer", "Tubing below the safety valve", "Downhole safety valve (SCSSV)", "Production casing and cement below the packer"]
    sec = ["Production casing above the packer", "Casing cement", "Wellhead and tubing hanger", "Christmas tree master valve"]
    x = 900
    s.path(f"M {x} 70 L {x + 60} 70", stroke=PRI, sw=6, dash="16 8"); s.text(x + 80, 80, "Primary barrier envelope", FS - 2, INK["ink"], 700, "start")
    for i, t in enumerate(pri): s.text(x + 80, 130 + i * 40, "• " + t, FSS - 5, INK["ink2"], 400, "start")
    s.path(f"M {x} 340 L {x + 60} 340", stroke=SEC, sw=6, dash="4 8"); s.text(x + 80, 350, "Secondary barrier envelope", FS - 2, INK["ink"], 700, "start")
    for i, t in enumerate(sec): s.text(x + 80, 400 + i * 40, "• " + t, FSS - 5, INK["ink2"], 400, "start")
    s.rect(x, 600, 680, 210, INK["ground"], stroke=INK["line"])
    s.block(x + 340, 705, "Simplified production well for illustration. Each well's own schematic shows its actual elements, test status and any common failure mode between the two envelopes (C-WEL-001, C-WEL-002).", 620, FSS - 5, INK["ink"])
    s.text(cx, bot + 30, "Reservoir", FSS - 4, INK["ink3"], 700)
    return s


def categories():
    C = [("Green", ST["good"], "Barriers verified; within acceptance criteria", "Normal surveillance and scheduled testing"),
         ("Yellow", "#E0C02E", "Degradation, uncertainty or abnormal annulus pressure", "Notify Wells Integrity; assess in the set time; restore"),
         ("Orange", "#E07A1F", "Degraded barrier or reduced barrier margin; elevated risk", "Technical review; operating restrictions; approved mitigation"),
         ("Red", ST["bad"], "Barrier failure or uncontrolled pressure or flow", "Stop the operation; secure the well; escalate to VP Wells")]
    s = Svg(520); w = 380; g = 13
    for i, (n, c, d, r) in enumerate(C):
        x = 20 + i * (w + g); y = 20 + (3 - i) * 50
        s.rect(x, y, w, 470 - y, tint(c, 0.82), stroke=c, sw=3)
        s.rect(x, y, w, 70, c, rx=14); s.rect(x, y + 50, w, 20, c, rx=0)
        s.text(x + w / 2, y + 48, n, FS + 2, "#FFFFFF" if n != "Yellow" else INK["ink"], 700)
        s.block(x + w / 2, y + 140, d, w - 40, FSS - 4, INK["ink"], 700)
        s.block(x + w / 2, y + 250, r, w - 40, FSS - 5, INK["ink2"])
    s.block(800, 500, "Category follows the barrier evidence, not the colour alone; every change is communicated to Operations", 1500, FSS - 5, INK["ink2"], 700)
    return s


FIGS = [dict(name="well-barrier-envelopes", draw=schematic, anchor=("The independence of the two barrier envelopes shall be assessed", "after"),
             caption="Primary and secondary barrier envelopes on a simplified production well",
             alt="Cross-section of a simplified production well: the primary barrier envelope (blue, dashed) runs from the production packer up the tubing to the downhole safety valve; the secondary envelope (red, dotted) is the production casing above the packer, wellhead, tubing hanger and Christmas tree master valve."),
        dict(name="well-categories", draw=categories, anchor=("A well in Red category shall have the affected operation stopped", "after"),
             caption="Well integrity categories and the response each requires",
             alt="Four steps rising from Green to Red: Green barriers verified, normal surveillance; Yellow degradation or abnormal annulus pressure, notify and assess; Orange elevated risk, restrictions and mitigation; Red barrier failure, stop, secure and escalate to the VP Wells.")]
