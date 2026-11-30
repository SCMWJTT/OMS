"""Figures for ACE-DOC-STD-001 Document and Records Management Standard."""
from one_svg import Svg, BR, INK, SEQ, tint, FS, FSS


def hierarchy():
    lv = [("1", "Manual and policies", "Chief Executive Officer"), ("2", "Standards", "System owner on the Executive Leadership Team"),
          ("3", "Procedures, plans and guidelines", "Function manager; Technical Authority endorses technical content"),
          ("4", "Work instructions, forms and registers", "Responsible supervisor or manager")]
    s = Svg(660); top, bh, apex, base_w = 40, 140, 300, 900; cx = 700
    cols = [INK["ink"], BR["teal"], "#2F7FB8", "#2E9A78"]
    for i, (n, t, who) in enumerate(lv):
        y0, y1 = top + i * bh, top + (i + 1) * bh - 8
        w0 = apex + (base_w - apex) * i / 4; w1 = apex + (base_w - apex) * (i + 1) / 4 - 8 * (base_w - apex) / (4 * bh)
        s.poly([(cx - w0 / 2, y0), (cx + w0 / 2, y0), (cx + w1 / 2, y1), (cx - w1 / 2, y1)], cols[i])
        s.text(cx, y0 + 56, f"Level {n}", FSS - 4, "#FFFFFF", 700)
        s.block(cx, y0 + 94, t, w0 - 60, FSS - 1, "#FFFFFF", 700)
    # authority labels on the left
    for i, (n, t, who) in enumerate(lv):
        y = top + i * bh + 66
        s.block(1370, y, who, 420, FSS - 4, INK["ink"])
        s.line(cx + (apex + (base_w - apex) * (i + 0.5) / 4) / 2 + 12, y, 1150, y, INK["line"], 2, "6 6")
    s.text(1370, 24, "DECISION AUTHORITY", FSS - 6, INK["ink3"], 700)
    # technical pillar
    s.rect(20, 40, 180, 552, tint("#7A4FA0", 0.85), stroke="#7A4FA0", sw=3)
    s.block(110, 260, "Engineering standards and specifications", 150, FSS - 3, "#7A4FA0", 700)
    s.block(110, 430, "Technical Authority, endorsed by the Technical Leadership Council", 150, FSS - 7, INK["ink2"])
    s.block(700, 630, "A lower-level document may add detail but never relax a higher-level requirement", 1100, FSS - 3, INK["ink2"], 700)
    return s


def lifecycle():
    st = [("Draft", "A, B, C…", "#7D8D95"), ("In Review", "A, B, C…", "#2F7FB8"), ("Approved", "01, 02, 03…", BR["teal"]),
          ("Superseded", "Kept in history", INK["ink"]), ("Withdrawn", "Retired with a record", INK["ink"])]
    s = Svg(580)
    pos = [(20, 60), (360, 60), (760, 60), (1180, 0), (1180, 150)]
    for (t, rev, c), (x, y) in zip(st, pos):
        s.box(x, y + (60 if x < 1100 else 0), 300 if x < 1100 else 400, 120, t, rev if rev[0].isupper() else "Revision " + rev, c, size=FS, subsize=FSS - 4)
    s.arrow([(320, 180), (360, 180)], BR["accent"], sw=5, head=10)
    s.arrow([(660, 180), (760, 180)], BR["accent"], sw=5, head=10)
    s.arrow([(1060, 160), (1180, 60)], INK["ink3"], sw=4, head=10)
    s.arrow([(1060, 200), (1180, 210)], INK["ink3"], sw=4, head=10)
    s.path("M 910 240 C 910 360, 170 360, 170 250", stroke=BR["accent"], sw=4, dash="12 8")
    s.arrow([(172, 270), (170, 244)], BR["accent"], sw=4, head=10)
    s.block(540, 390, "Revision or periodic review starts a new draft; the approved issue stays current until replaced", 900, FSS - 3, INK["ink2"])
    s.rect(20, 450, 1560, 110, INK["ground"], stroke=INK["line"])
    s.block(800, 505, "Issue has two actions: Document Control publishes the approved source; the line manager makes it effective through briefings, training and site copies (§4.3)", 1500, FSS - 3, INK["ink"])
    return s


FIGS = [
    dict(name="document-hierarchy", draw=hierarchy, anchor=("Level", "after", "tbl"),
         caption="ACE document hierarchy and the authority that approves each level",
         alt="Pyramid of four levels: manual and policies approved by the CEO; standards by the system owner on the ELT; procedures, plans and guidelines by the function manager; work instructions, forms and registers by the supervisor. A separate pillar shows engineering standards and specifications approved by the Technical Authority."),
    dict(name="document-status", draw=lifecycle, anchor=("Status", "after", "tbl"),
         caption="Document status life cycle, revision lettering and numbering, and the two actions of issue",
         alt="Draft and In Review use letter revisions; Approved uses numbered revisions; an approved issue becomes Superseded or Withdrawn. A revision starts a new draft while the approved issue stays current."),
]
