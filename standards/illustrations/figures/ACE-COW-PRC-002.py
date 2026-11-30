"""Figures for ACE-COW-PRC-002 Isolation and Reinstatement Procedure."""
from one_svg import Svg, BR, INK, SEQ, tint, text_fg, FS, FSS


def methods():
    rows = [("Positive isolation", "Spade, blind or spectacle blind fitted; spool removed or physical break", "Required by the Standard, by risk, for intrusive work and for confined-space entry", BR["teal"]),
            ("Double block and bleed", "Two closed, locked valves with a proven-open bleed between them", "Where the approved criteria accept valve isolation and leakage can be proved", "#2F7FB8"),
            ("Single valve isolation", "One closed, locked valve", "Only for low-energy systems within the approved criteria", "#7D8D95"),
            ("Electrical and instrumented", "Lock-out at the source, prove dead, earth; instrumented isolation only as approved", "Not interchangeable with process isolation", "#7A4FA0")]
    s = Svg(740); y = 60; h = 140
    s.text(30, 36, "SECURITY", FSS - 3, INK["ink3"], 700, "start")
    s.arrow([(90, 60), (90, 60 + 3 * (h + 20) - 20)], INK["ink3"], sw=4, head=10, start_head=False)
    s.text(110, 92, "highest", FSS - 4, INK["ink3"], 400, "start"); s.text(110, 60 + 3 * (h + 20) - 40, "lowest", FSS - 4, INK["ink3"], 400, "start")
    for i, (t, what, when, c) in enumerate(rows):
        yy = y + i * (h + 20) + (30 if i == 3 else 0)
        s.box(200, yy, 420, h, t, None, c, size=FS - 2)
        s.rect(640, yy, 940, h, INK["panel"], stroke=INK["line"])
        s.block(1110, yy + 44, what, 880, FSS - 1, INK["ink"], 700)
        s.block(1110, yy + 102, when, 880, FSS - 3, INK["ink2"])
    s.line(200, y + 3 * (h + 20) + 5, 1580, y + 3 * (h + 20) + 5, INK["line"], 3, "10 8")
    return s


def lockbox():
    s = Svg(620)
    # isolation points
    pts = ["Valve V-101", "Valve V-104", "Breaker MCC-3", "Blind B-07"]
    for i, p in enumerate(pts):
        y = 40 + i * 120
        s.box(30, y, 300, 90, p, "system lock + tag", "#57656C", size=FSS, subsize=FSS - 5)
        s.arrow([(330, y + 45), (560, 300)], INK["ink3"], sw=3, head=9)
    s.block(180, 545, "Isolating Authority locks every point and puts the keys in the box", 320, FSS - 3, INK["ink2"])
    # lockbox
    s.rect(580, 170, 380, 260, BR["teal"]); s.rect(640, 120, 260, 70, "none", stroke=BR["teal"], sw=18, rx=30)
    s.block(770, 260, "Group lockbox", 340, FS, "#FFFFFF", 700)
    s.block(770, 330, "Keys to every system lock", 340, FSS - 3, "#FFFFFF")
    # personal locks
    for i in range(5):
        x = 600 + i * 72
        s.rect(x, 440, 54, 60, BR["accent"], rx=8); s.path(f"M {x + 12} 440 L {x + 12} 418 Q {x + 27} 396 {x + 42} 418 L {x + 42} 440", stroke=BR["accent"], sw=7)
    s.block(770, 545, "Each exposed worker adds a personal lock", 360, FSS - 3, INK["ink2"])
    # rules
    rules = [("1", "Keys cannot leave the box while any personal lock is on it."),
             ("2", "Each worker removes only their own lock, at the end of their exposure."),
             ("3", "An abandoned lock is removed only through the controlled removal process (§7)."),
             ("4", "The last lock off returns control to the Isolating Authority for reinstatement (§9–10).")]
    for i, (n, t) in enumerate(rules):
        y = 70 + i * 135
        s.num(1040, y + 40, n, BR["accent"], r=26)
        from one_svg import wrap
        ls = wrap(t, 480, FSS - 2); s.lines(1090, y + 40 - (len(ls) - 1) * 15 + 8, ls, FSS - 2, INK["ink"], 400, "start")
    return s


FIGS = [
    dict(name="isolation-methods", draw=methods, anchor=("The isolation method shall be selected from the hazard", "after"),
         caption="Isolation methods in order of security and when each may be used",
         alt="Ladder of isolation methods from most to least secure: positive isolation, double block and bleed, single valve isolation; electrical and instrumented isolation shown separately as not interchangeable with process isolation."),
    dict(name="group-lockbox", draw=lockbox, anchor=("Each exposed worker shall apply a personal lock to the group lockbox", "after"),
         caption="Group lockbox principle: system locks, keys in the box, personal locks on the box",
         alt="Isolation points each with a system lock; the keys go into a group lockbox; each exposed worker places a personal lock on the box; four rules for removing locks."),
]
