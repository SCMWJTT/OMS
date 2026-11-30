"""Figures for ACE-OPS-PRA-001 Operating Envelopes and Integrity Operating Windows Practice."""
from one_svg import Svg, BR, INK, RK, ST, tint, FS, FSS


def bands():
    B = [("Design limit", "Engineering review and MOC to change", "#17262E"),
         ("Safety limit or trip", "Functional-safety review to change a set-point", "#C8402F"),
         ("Critical IOW", "Restore now; notify Area Authority and TA", "#D9605F"),
         ("Standard IOW", "Correct promptly; investigate by duration and trend", "#F0A86F"),
         ("Informational IOW", "Trend, evaluate, escalate if sustained", "#F3D97A")]
    s = Svg(760); x0, x1 = 60, 760; cyc = 380; step = 62
    for i, (t, r, c) in enumerate(B):
        off = (len(B) - i) * step
        s.rect(x0 + i * 26, cyc - off - 50, (x1 - x0) - i * 52, 2 * off + 100, c, rx=10)
    s.rect(x0 + 5 * 26, cyc - 50, (x1 - x0) - 5 * 52, 100, "#9ACFA8", rx=10)
    s.block((x0 + x1) / 2, cyc, "Operating target", 300, FS - 2, INK["ink"], 700)
    # labels for upper side
    for i, (t, r, c) in enumerate(B):
        off = (len(B) - i) * step; y = cyc - off - 50 + 31
        s.line(x1 - i * 26 - 8, y, 900, y, INK["ink3"], 2, "6 6")
        s.rect(900, y - 24, 22, 22, c, rx=4)
        s.text(936, y - 6, t, FSS - 1, INK["ink"], 700, "start")
        s.text(936, y + 24, r, FSS - 5, INK["ink2"], 400, "start")
    y = cyc; s.line(x1 - 5 * 26 - 8, y, 900, y, INK["ink3"], 2, "6 6"); s.rect(900, y - 24, 22, 22, "#9ACFA8", rx=4)
    s.text(936, y - 6, "Operating target", FSS - 1, INK["ink"], 700, "start"); s.text(936, y + 24, "Optimise inside every approved limit", FSS - 5, INK["ink2"], 400, "start")
    s.arrow([(30, 700), (30, 60)], INK["ink3"], sw=4, head=10, start_head=True)
    s.raw(f'<text x="20" y="380" font-family="Segoe UI, DejaVu Sans, Arial, sans-serif" font-size="{FSS - 4}" font-weight="700" fill="{INK["ink3"]}" text-anchor="middle" transform="rotate(-90 20 380)">PARAMETER VALUE (high and low sides)</text>')
    s.block(1180, 690, "Inner limits never override outer ones. Three standard-IOW excursions in 30 days are reported (§6).", 760, FSS - 4, INK["ink2"], 700)
    return s


FIGS = [dict(name="limit-bands", draw=bands, anchor=("Every IOW shall be classified as critical, standard or informational", "after"),
             caption="Nested operating limits around the operating target, with the response each band demands",
             alt="Nested bands around an operating target: informational IOW, standard IOW, critical IOW, safety limit or trip, and design limit on the outside, each with its response, on both the high and low sides of a parameter.")]
