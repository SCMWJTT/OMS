"""Figures for ACE-AIM-PRA-001 Risk-Based Inspection and Corrosion Management Practice."""
from one_svg import Svg, BR, INK, RK, tint, FS, FSS


def intervals():
    s = Svg(730)
    s.box(20, 20, 470, 150, "Probability of failure", "Mechanism, corrosion rate, wall loss, prior findings, inspection effectiveness", "#2F6F8F", size=FSS, subsize=FSS - 7)
    s.box(20, 190, 470, 150, "Consequence of failure", "People, environment, asset and production, reputation", "#C8402F", size=FSS, subsize=FSS - 7)
    s.arrow([(500, 180), (600, 180)], BR["accent"], sw=5, head=11)
    s.box(610, 110, 300, 140, "ACE Risk Matrix", "category", INK["ink"], size=FSS, subsize=FSS - 5)
    s.arrow([(920, 180), (1000, 180)], BR["accent"], sw=5, head=11)
    s.block(1290, 140, "Interval = the shorter of the default maximum and the remaining-life fraction", 540, FSS - 3, INK["ink"], 700)
    s.block(1290, 230, "The limiting basis and the calculation are recorded for every interval (§5)", 540, FSS - 5, INK["ink2"])
    rows = [("Very high", RK["very_high"], 1, "or 0.25 × remaining life", "No extension"),
            ("High", RK["high"], 3, "or 0.5 × remaining life", "Extension only with TA approval and validated monitoring"),
            ("Medium", RK["medium"], 5, "or 0.5 × remaining life", "Extension by RBI review"),
            ("Low", RK["low"], 10, "or 0.5 × remaining life", "Extension by RBI review")]
    y0 = 370; x0 = 250; sc = 58; rh = 78
    for yr in (0, 1, 3, 5, 10):
        s.line(x0 + yr * sc, y0 - 10, x0 + yr * sc, y0 + 4 * rh, INK["line"], 2, "6 6"); s.text(x0 + yr * sc, y0 + 4 * rh + 28, f"{yr} y", FSS - 6, INK["ink3"])
    for i, (r, c, yrs, rl, ext) in enumerate(rows):
        y = y0 + i * rh
        s.pill(20, y, 210, 58, r, c, FSS - 4, INK["ink"])
        s.rect(x0, y + 8, yrs * sc, 42, c, rx=8)
        s.text(x0 + 10 * sc + 50, y + 26, f"{yrs} year{'s' if yrs > 1 else ''} {rl}", FSS - 4, INK["ink"], 700, "start")
        s.text(x0 + 10 * sc + 50, y + 56, ext, FSS - 7, INK["ink2"], 400, "start")
    return s


FIGS = [dict(name="rbi-intervals", draw=intervals, anchor=("Risk category (ACE Risk Matrix)", "after", "tbl"),
             caption="From probability and consequence of failure to the maximum inspection interval",
             alt="Probability and consequence of failure are rated on the ACE Risk Matrix; the category sets the default maximum inspection interval: very high 1 year, high 3 years, medium 5 years, low 10 years, each capped by a fraction of remaining life, with the extension rule for each.")]
