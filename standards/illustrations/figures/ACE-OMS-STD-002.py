"""Figures for ACE-OMS-STD-002 Deviation and Exemption Standard."""
from one_svg import Svg, BR, INK, RK, tint, FS, FSS


def limits():
    s = Svg(820); x0 = 420; scale = 5.6  # units per day
    rows = [("Low", RK["low"], 180, "Accountable Supervisor or L4 Lead"), ("Medium", RK["medium"], 90, "Function Manager or Area Authority (L3)"),
            ("High", RK["high"], 30, "Relevant Vice President (L2)"), ("Very High", RK["very_high"], 0, "No routine deviation: exposure not permitted")]
    s.text(x0, 40, "MAXIMUM INITIAL PERIOD (days)", FSS - 5, INK["ink3"], 700, "start")
    for d in (0, 30, 90, 180):
        s.line(x0 + d * scale, 60, x0 + d * scale, 440, INK["line"], 2, "6 6"); s.text(x0 + d * scale, 470, str(d), FSS - 4, INK["ink3"], 400)
    for i, (r, c, d, who) in enumerate(rows):
        y = 80 + i * 90
        s.pill(40, y, 200, 64, r, c, FSS - 2, INK["ink"])
        if d:
            s.rect(x0, y + 6, d * scale, 52, c, rx=8); s.text(x0 + d * scale + 16, y + 42, f"{d} days", FSS - 3, INK["ink"], 700, "start")
            inside = d * scale > len(who) * 12 + 40
            s.text(x0 + 18 if inside else x0 + d * scale + 140, y + 42, who, FSS - 5, INK["ink"] if inside else INK["ink2"], 400, "start")
        else:
            s.text(x0 + 16, y + 42, who, FSS - 5, INK["ink2"], 700, "start")
    # lifecycle
    y = 540; st = [("Request", "#7D8D95"), ("TA endorses, manager accepts risk", "#2F7FB8"), ("Preconditions verified; shifts briefed", BR["teal"]),
                   ("Active and monitored", BR["accent"]), ("Restored and closed", "#2E9A78")]
    w = 1560 / len(st)
    for i, (t, c) in enumerate(st):
        s.chevron(20 + i * w, y, w + (10 if i < len(st) - 1 else 0), 130, t, c, first=(i == 0), size=FSS - 4)
    xa = 20 + 3 * w + w / 2
    s.path(f"M {xa - 80} {y + 140} C {xa - 80} {y + 230}, {xa + 80} {y + 230}, {xa + 80} {y + 140}", stroke=BR["accent"], sw=4)
    s.arrow([(xa + 80, y + 160), (xa + 80, y + 136)], BR["accent"], sw=4, head=9)
    s.text(xa, y + 250, "One extension at most, before expiry", FSS - 5, INK["ink2"], 700)
    s.rect(20, y + 180, 760, 90, tint("#C8402F", 0.88), stroke="#C8402F", sw=2)
    s.block(400, y + 225, "Expiry without a replacement approval: stop the work or put the equipment in its safe state (§5.3)", 720, FSS - 5, INK["ink"], 700)
    return s


FIGS = [dict(name="deviation-periods", draw=limits, anchor=("Low-risk departures may be proposed for up to 180 days", "after"),
             caption="Deviation periods and acceptance authority by residual risk, and the deviation life cycle",
             alt="Bars show the maximum initial deviation period: Low 180 days, Medium 90 days, High 30 days, Very High not permitted, with the authority for each. Below, the life cycle: request, endorsement and acceptance, preconditions verified, active and monitored with at most one extension, restored and closed; expiry without approval means stop or safe state.")]
