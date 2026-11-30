"""Figures for ACE-INC-STD-001 Incident Reporting and Investigation Standard."""
from one_svg import Svg, BR, INK, SEQ, RK, tint, FS, FSS


def event_to_learning():
    steps = [("Report", "§2"), ("Classify actual and potential", "§3"), ("Notify and escalate", "§4"), ("Investigate", "§5–6"),
             ("Act and verify", "§7"), ("Share lessons", "§8"), ("Trend and assure", "§9")]
    s = Svg(720); n = len(steps); w = 1560 / n; y = 20; h = 140
    for i, (t, sec) in enumerate(steps):
        x = 20 + i * w
        s.chevron(x, y, w + (10 if i < n - 1 else 0), h, t, BR["accent"] if i == 3 else SEQ[0] if i < 3 else "#2E9A78", first=(i == 0), size=FSS - 1)
        s.text(x + w / 2 + 6, y + h + 34, sec, FSS - 3, INK["ink3"], 700)
    # investigation levels as steps
    xi = 20 + 3 * w + w / 2 + 6
    s.arrow([(xi, y + h + 50), (xi, 330)], BR["accent"], sw=4, head=10)
    lv = [("Local fact-finding", "Low actual and low credible potential", "Area Authority delegate; HSE review", RK["low"]),
          ("Structured investigation", "Medium or high potential, repeat event, failed control", "Area Authority or competent lead; multidisciplinary panel", RK["medium"]),
          ("Major or systemic investigation", "Very High credible potential, serious harm or major accident", "Independent team appointed by VP HSE & Compliance", RK["very_high"])]
    for i, (t, trig, who, c) in enumerate(lv):
        x = 40 + i * 420; top = 450 - i * 100; hh = 700 - top
        s.rect(x, top, 400, hh, tint(c, 0.5), stroke=c, sw=3)
        s.rect(x, top, 400, 16, c, rx=4)
        s.block(x + 200, top + 56, t, 370, FSS - 1, INK["ink"], 700)
        s.block(x + 200, top + 126, trig, 360, FSS - 5, INK["ink"])
        s.block(x + 200, top + 196, who, 360, FSS - 5, INK["ink2"])
    s.arrow([(1310, 690), (1310, 270)], INK["ink3"], sw=5, head=11)
    s.text(1300, 250, "Credible potential", FSS - 4, INK["ink3"], 700, "middle")
    s.block(1460, 480, "Escalate on the credible potential, not the actual outcome (§4.3)", 240, FSS - 3, INK["ink2"], 700)
    return s


FIGS = [dict(name="event-to-learning", draw=event_to_learning, anchor=("2 What to report and when", "before"),
             caption="From event to learning: the incident process and the three investigation levels",
             alt="Seven stages: report, classify, notify and escalate, investigate, act and verify, share lessons, trend and assure. Investigation has three levels rising with credible potential: local fact-finding, structured investigation, and major or systemic investigation led by an independent team.")]
