"""Figures for ACE-COW-PRC-001 Permit to Work Procedure."""
from one_svg import Svg, BR, INK, SEQ, tint, FS, FSS


def lifecycle():
    steps = [("Request", "§4", "Work requester"), ("Prepare and assess", "§4", "Requester and Issuer"), ("Verify at worksite", "§5", "Issuer and Performing Authority"),
             ("Issue", "§5", "Permit Issuer"), ("Execute and monitor", "§6", "Performing Authority"), ("Complete and hand back", "§9", "Performing Authority"),
             ("Close", "§9", "Issuer and Area Authority")]
    s = Svg(630); n = len(steps); w = 1560 / n; y = 30; h = 150
    cols = ["#2F6F8F", "#2F6F8F", "#2F6F8F", BR["teal"], BR["accent"], "#2E9A78", INK["ink"]]
    for i, (t, sec, who) in enumerate(steps):
        x = 20 + i * w
        s.chevron(x, y, w + (10 if i < n - 1 else 0), h, t, cols[i], first=(i == 0), size=FSS)
        s.text(x + w / 2 + 8, y + h + 36, sec, FSS - 2, INK["ink3"], 700)
        s.block(x + w / 2 + 8, y + h + 80, who, w - 30, FSS - 4, INK["ink2"])
    yl = 360; cw = 500; xe = 20 + 4 * w + w / 2 + 8
    s.card(20, yl, cw, 250, "Before issue", "Isolation certificate and any gas test valid and attached; crew briefed in a recorded toolbox talk", "#2F6F8F", size=FSS - 3, hh=92)
    s.card(550, yl, cw, 250, "Suspend, hand over or extend (§8)", "Stop when conditions change. Revalidate worksite, isolation, gas tests and crew before restart; the incoming Performing Authority accepts each handover", BR["accent"], size=FSS - 3, hh=92)
    s.card(1080, yl, cw, 250, "Closure is not return to service", "Isolations come off under ACE-COW-PRC-002; equipment returns only after reinstatement checks", INK["ink"], size=FSS - 3, hh=92)
    s.arrow([(xe - 20, y + h + 118), (xe - 20, yl - 6)], BR["accent"], sw=4, head=10)
    s.arrow([(xe + 20, yl - 6), (xe + 20, y + h + 118)], BR["accent"], sw=4, head=10)
    return s


FIGS = [dict(name="ptw-lifecycle", draw=lifecycle, anchor=("2 Permit applicability and work classification", "before"),
             caption="Permit lifecycle, accountable roles and the suspension and handover loop",
             alt="Seven permit stages: request, prepare and assess, verify at worksite, issue, execute and monitor, complete and hand back, close, with the role for each. During execution work can be suspended, handed over or extended after revalidation. Notes: isolation certificate and gas test valid before issue; permit closure is not return to service.")]
