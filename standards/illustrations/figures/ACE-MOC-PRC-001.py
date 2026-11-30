"""Figures for ACE-MOC-PRC-001 Management of Change Procedure."""
from one_svg import Svg, BR, INK, SEQ, tint, FS, FSS


def lifecycle():
    states = [("Registered", "Screening complete", "§2"), ("Under review", "Study and TA conditions complete", "§3"),
              ("Approved for implementation", "Permits and work control authorised", "§4–5"),
              ("Ready for start-up", "Area Authority release", "§6"), ("Operating and verification", "Close-out evidence complete", "§6.3"),
              ("Closed", "Approved history retained", "§8")]
    s = Svg(520); n = len(states); gap = 36; w = (1600 - 40 - gap * (n - 1)) / n; y = 20; h = 260
    cols = [tint(BR["teal"], 0.0), "#2F6F8F", "#2F7FB8", BR["accent"], "#2E9A78", INK["ink"]]
    for i, (st, exit_, sec) in enumerate(states):
        x = 20 + i * (w + gap)
        s.card(x, y, w, h, st, "Exit: " + exit_, cols[i], size=FSS - 1, hsize=23, hh=96)
        s.pill(x + w / 2 - 50, y + h + 18, 100, 40, sec, INK["line2"], FSS - 2, INK["ink2"])
        if i < n - 1: s.arrow([(x + w + 4, y + h / 2 + 20), (x + w + gap - 4, y + h / 2 + 20)], BR["accent"], sw=5, head=11)
    # cancelled branch
    yb = 430; ys = y + h + 66; x0 = 20 + w / 2; x3 = 20 + 3 * (w + gap) + w / 2
    for i in range(4):
        cx = 20 + i * (w + gap) + w / 2
        s.path(f"M {cx} {ys} L {cx} {yb - 30}", stroke=INK["ink3"], sw=3, dash="10 8")
    s.path(f"M {x0} {yb - 30} L {x3} {yb - 30}", stroke=INK["ink3"], sw=3, dash="10 8")
    s.arrow([(x0, yb - 30), (x0, yb - 6)], INK["ink3"], sw=3, head=9)
    s.rect(20, yb - 4, 1560, 70, INK["ground"], stroke=INK["line"])
    s.text(44, yb + 40, "Cancelled or superseded", FS, INK["ink"], 700, "start")
    s.text(500, yb + 40, "Any state before start-up can end here: record the reason and link the new scope", FSS, INK["ink2"], 400, "start")
    return s


def approval():
    steps = [("Change owner", "Confirms the package is complete; names approvers"),
             ("Technical Authorities", "Sign technical endorsements and conditions"),
             ("Area Authority", "Agrees site risk, operating window, interfaces and PSSR"),
             ("Risk acceptance authority", "Signs the residual risk decision (ACE-RSK-STD-001)"),
             ("Change approver", "Authorises implementation; status moves to Approved")]
    s = Svg(640); n = len(steps); w = 1560 / n; y = 40; h = 210
    for i, (who, what) in enumerate(steps):
        x = 20 + i * w
        s.chevron(x, y, w + (12 if i < n - 1 else 0), h, who, SEQ[i] if i < 4 else INK["ink"], first=(i == 0), size=FSS + 1)
        s.block(x + w / 2 + 6, y + h + 64, what, w - 40, FSS - 2, INK["ink2"])
        s.num(x + 40 + (20 if i else 0), y + 34, str(i + 1), BR["accent"], r=20)
    # releases
    yk = 420
    s.line(20, yk - 34, 1580, yk - 34, INK["line"], 2)
    s.text(800, yk - 6, "A signed MOC does not release work or start-up. Each needs its own control:", FS, INK["ink"], 700)
    keys = [("Work release", "Permit to work, isolations and SIMOPS approved (ACE-COW-STD-001)", "#2F6F8F"),
            ("Start-up release", "PSSR findings closed and barrier tests passed; Area Authority signs (§6)", BR["accent"]),
            ("Deviation", "A departure from a mandatory requirement needs a separate deviation (ACE-OMS-STD-002)", "#7A4FA0")]
    kw = 500; kg = 30
    for i, (t, b, c) in enumerate(keys):
        s.card(20 + i * (kw + kg), yk + 24, kw, 180, t, b, c)
    return s


FIGS = [
    dict(name="moc-lifecycle", draw=lifecycle, anchor=("2 Initiating and screening", "before"),
         caption="MOC states and the exit decision that moves a change from one state to the next",
         alt="Six MOC states in sequence: Registered, Under review, Approved for implementation, Ready for start-up, Operating and verification, Closed, each with its exit decision and procedure section; any state before start-up can end as Cancelled or superseded."),
    dict(name="moc-approval", draw=approval, anchor=("Work shall not be released based on the presence of a signed MOC alone", "after"),
         caption="MOC approval sequence and the separate releases a signed MOC does not replace",
         alt="Five approval steps: change owner, Technical Authorities, Area Authority, risk acceptance authority, change approver. Below, three separate controls: work release by permit, start-up release by PSSR, and deviation for departures from mandatory requirements."),
]
