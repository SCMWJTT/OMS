"""Figures for ACE-PSM-STD-001 Process Safety and Hazard Study Standard."""
from one_svg import Svg, BR, INK, SEQ, tint, text_fg, wrap, FS, FSS


def layers():
    L = [("Process design", "#17262E"), ("Basic process control (BPCS)", "#0B5563"), ("Alarms and operator response", "#2F6F8F"),
         ("SIS and ESD functions", "#2F7FB8"), ("Pressure relief", "#2E9A78"), ("Containment and fire protection", "#6E9A2E"),
         ("Site emergency response", "#D6A21E"), ("Community and agency response", "#E07A1F")]
    s = Svg(720); cx, base = 510, 660; n = len(L); step = 54
    for i in range(n - 1, -1, -1):
        r = 110 + i * step
        s.path(f"M {cx - r} {base} A {r} {r} 0 0 1 {cx + r} {base} Z", fill=L[i][1])
    s.block(cx, base - 45, "Hazard", 200, FS, "#FFFFFF", 700)
    s.line(cx - 110 - (n - 1) * step, base, cx + 110 + (n - 1) * step, base, INK["ink3"], 3)
    row = lambda i: 150 + (n - 1 - i) * 62
    for i, (t, c) in enumerate(L):
        s.rect(1150, row(i) - 22, 30, 30, c, rx=6); s.text(1196, row(i), t, FSS - 3, INK["ink"], 400, "start")
    for lab, a, b in (("Mitigation", 7, 4), ("Prevention", 3, 0)):
        s.line(1125, row(a) - 24, 1125, row(b) + 12, INK["ink3"], 4); ym = (row(a) + row(b)) / 2 - 6
        s.raw(f'<text x="1100" y="{ym}" font-family="Segoe UI, DejaVu Sans, Arial, sans-serif" font-size="{FSS - 3}" font-weight="700" fill="{INK["ink3"]}" text-anchor="middle" transform="rotate(-90 1100 {ym})">{lab}</text>')
    s.block(800, 40, "A layer earns LOPA credit only if it is independent, specific, auditable, reliable and available (§6.2)", 1500, FSS - 2, INK["ink2"], 700)
    return s


def bowtie():
    s = Svg(780); cx, cy = 800, 400
    threats = ["Blocked export with compressor running", "Control loop or transmitter failure", "Overpressure during start-up or commissioning"]
    prev = [["Pressure control design", "Valve line-up checks"], ["Independent high-pressure trip", "Diagnostic coverage"], ["Controlled start-up procedure", "Pre-start testing"]]
    cons = ["Gas release, possible ignition and injury", "Escalation to adjacent equipment and production loss"]
    mit = [["ESD isolation", "Fire and gas detection"], ["Segregation and passive protection", "Emergency response"]]
    s.box(cx - 130, 40, 260, 80, "Hazard", "High-pressure gas", INK["ink"], size=FSS - 2, subsize=FSS - 6)
    s.line(cx, 120, cx, cy - 110, INK["ink"], 5)
    for i, t in enumerate(threats):
        y = 150 + i * 190; ym = y + 60
        s.box(20, y, 240, 120, t, None, "#57656C", size=FSS - 5)
        s.line(260, ym, 620, ym, INK["ink3"], 4); s.line(620, ym, cx - 105, cy + (ym - cy) * 0.25, INK["ink3"], 4)
        for j, b in enumerate(prev[i]):
            s.box(290 + j * 168, ym - 52, 148, 104, b, None, BR["teal"], size=FSS - 7, rx=8)
    for i, t in enumerate(cons):
        y = 210 + i * 260; ym = y + 70
        s.box(1340, y, 240, 140, t, None, "#C8402F", size=FSS - 5)
        s.line(cx + 105, cy + (ym - cy) * 0.25, 980, ym, INK["ink3"], 4); s.line(980, ym, 1340, ym, INK["ink3"], 4)
        for j, b in enumerate(mit[i]):
            s.box(1000 + j * 168, ym - 52, 148, 104, b, None, BR["accent"], size=FSS - 7, rx=8)
    s.circle(cx, cy, 110, "#C8402F")
    s.block(cx, cy - 6, "Loss of containment, CPF gas train", 180, FSS - 2, "#FFFFFF", 700)
    s.text(290 + 158, 735, "PREVENTION BARRIERS", FSS - 4, BR["teal"], 700)
    s.text(1000 + 158, 735, "MITIGATION BARRIERS", FSS - 4, BR["accent"], 700)
    s.rect(620, 600, 360, 110, INK["ground"], stroke=INK["line"])
    s.block(800, 655, "Escalation factors: unavailable trip, inhibited detector, common utility loss", 330, FSS - 6, INK["ink2"])
    return s


FIGS = [
    dict(name="protection-layers", draw=layers, anchor=("Human response: an operator response is credited only", "after"),
         caption="Layers of protection around a process hazard, from design to community response",
         alt="Concentric layers around a hazard: process design, basic process control, alarms and operator response, safety instrumented systems and ESD, pressure relief, physical protection, site emergency response, community response. Inner layers prevent, outer layers mitigate."),
    dict(name="bowtie-cpf", draw=bowtie, anchor=("Bow-tie part", "after", "tbl"),
         caption="Worked bow-tie for loss of containment in the CPF gas train",
         alt="Bow-tie with three threats on the left, each with two prevention barriers, a central top event of loss of containment in the CPF gas train, and two consequences on the right, each with two mitigation barriers; escalation factors noted below."),
]
