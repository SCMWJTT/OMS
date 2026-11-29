#!/usr/bin/env python3
"""Draws the flat illustrations used by the sample ACE news stories and highlights (no real people, brands or places).
Usage: python3 make_illustrations.py <repo-root>   -> company/news/images/*.svg, data/highlights/images/*.svg"""
import os, sys, math, random
ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
random.seed(7)
W, H = 1600, 900

def svg(body, defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs}</defs>{body}</svg>'

def sky(top, bottom, id_="sky"):
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'

def sea(y, c1, c2, waves=True):
    s = f'<rect x="0" y="{y}" width="{W}" height="{H-y}" fill="{c1}"/>'
    if waves:
        for i in range(14):
            yy = y + 18 + i * (H - y) / 14; x0 = random.randint(-200, 200)
            s += f'<path d="M{x0} {yy:.0f} ' + " ".join(f"q 40 -8 80 0 t 80 0" for _ in range(24)) + f'" fill="none" stroke="{c2}" stroke-width="3" opacity="{0.25 + i * 0.03:.2f}"/>'
    return s

def person(x, y, s=1.0, body="#E07A1F", head="#7A4B2A", hat="#F2C14E"):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-14" y="-62" width="28" height="44" rx="10" fill="{body}"/>'
            f'<rect x="-12" y="-20" width="10" height="32" rx="4" fill="#2E3B44"/><rect x="2" y="-20" width="10" height="32" rx="4" fill="#2E3B44"/>'
            f'<circle cx="0" cy="-76" r="12" fill="{head}"/><path d="M-15 -80 a15 13 0 0 1 30 0 z" fill="{hat}"/></g>')

def platform(x, y, s=1.0, deck="#3E5560", leg="#2E4049", accent="#E07A1F"):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    for lx in (-150, -60, 60, 150):
        g += f'<rect x="{lx-9}" y="0" width="18" height="260" fill="{leg}"/>'
    g += f'<path d="M-150 60 L150 160 M150 60 L-150 160 M-150 160 L150 250 M150 160 L-150 250" stroke="{leg}" stroke-width="7"/>'
    g += f'<rect x="-200" y="-30" width="400" height="34" fill="{deck}"/><rect x="-185" y="-110" width="210" height="80" fill="#F4F1EA"/>'
    g += ''.join(f'<rect x="{-175 + i*40}" y="-95" width="24" height="16" fill="#9FB7C2"/>' for i in range(5))
    g += f'<rect x="40" y="-90" width="140" height="60" fill="{accent}"/><rect x="60" y="-180" width="16" height="90" fill="#C9CED1"/><rect x="100" y="-150" width="22" height="60" fill="#5C6E77"/>'
    g += f'<path d="M-185 -110 L-185 -150 L-60 -150 L-60 -110" fill="#2F7FB8"/><ellipse cx="-122" cy="-152" rx="66" ry="7" fill="#E9E4D8"/>'
    g += f'<path d="M150 -30 L250 -170" stroke="#F2C14E" stroke-width="10"/><path d="M250 -170 L250 -60" stroke="#444" stroke-width="2"/>'
    return g + '</g>'

def helicopter(x, y, s=1.0, c="#C8402F"):
    return (f'<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="0" rx="70" ry="34" fill="{c}"/><path d="M60 -8 L190 -14 L190 2 L60 14 z" fill="{c}"/>'
            f'<rect x="182" y="-34" width="10" height="40" fill="{c}"/><path d="M-36 -18 a40 24 0 0 1 56 -8 L20 0 L-40 0 z" fill="#BFD9E6"/>'
            f'<rect x="-4" y="-46" width="8" height="14" fill="#333"/><rect x="-150" y="-50" width="300" height="6" rx="3" fill="#333"/>'
            f'<path d="M-40 34 L-50 52 M40 34 L50 52 M-70 52 L70 52" stroke="#333" stroke-width="6"/></g>')

def boat(x, y, s=1.0, hull="#2F7FB8"):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M-260 0 L240 0 L200 70 L-240 70 z" fill="{hull}"/><rect x="-260" y="-8" width="500" height="12" fill="#F4F1EA"/>'
            f'<rect x="80" y="-120" width="140" height="112" fill="#F4F1EA"/><rect x="95" y="-104" width="110" height="26" fill="#3E5560"/>'
            f'<rect x="-230" y="-48" width="80" height="40" fill="#E07A1F"/><rect x="-140" y="-48" width="80" height="40" fill="#6E9A2E"/><rect x="-50" y="-48" width="80" height="40" fill="#D6A21E"/>'
            f'<rect x="-185" y="-88" width="80" height="40" fill="#7A4FA0"/><rect x="200" y="-160" width="8" height="40" fill="#5C6E77"/></g>')

def plant(x, y, s=1.0):
    g = f'<g transform="translate({x},{y}) scale({s})">'
    g += '<rect x="-420" y="-40" width="840" height="40" fill="#5C6E77"/>'
    for i, (cx, h, w) in enumerate([(-330, 300, 46), (-250, 380, 54), (-170, 260, 40)]):
        g += f'<rect x="{cx-w/2}" y="{-40-h}" width="{w}" height="{h}" rx="{w/2}" fill="#C9CED1"/>' + ''.join(f'<rect x="{cx-w/2-6}" y="{-40-h+j*60+30}" width="{w+12}" height="8" fill="#9AA5AB"/>' for j in range(h // 60))
    for i, cx in enumerate((-40, 80, 200)):
        g += f'<ellipse cx="{cx}" cy="-120" rx="52" ry="18" fill="#B9C1C5"/><rect x="{cx-52}" y="-120" width="104" height="80" fill="#C9CED1"/>'
    g += '<path d="M-420 -150 L360 -150" stroke="#8C979D" stroke-width="10"/><path d="M-420 -200 L300 -200" stroke="#E07A1F" stroke-width="8"/>'
    g += '<rect x="330" y="-520" width="16" height="480" fill="#8C979D"/><path d="M338 -520 q -40 -60 0 -120 q 20 50 40 10 q 10 70 -40 110z" fill="#F2A33A"/><path d="M338 -530 q -18 -40 0 -70 q 12 30 22 6 q 4 40 -22 64z" fill="#FCE38A"/>'
    return g + '</g>'

def pumpjack(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-90" y="-10" width="180" height="14" fill="#3E5560"/><path d="M-20 -10 L0 -120 L20 -10" fill="none" stroke="#3E5560" stroke-width="10"/>'
            f'<rect x="-110" y="-136" width="200" height="16" rx="6" fill="#E07A1F"/><path d="M-110 -128 a 26 40 0 0 0 0 70" fill="#E07A1F"/><path d="M-104 -60 L-104 -10" stroke="#333" stroke-width="3"/>'
            f'<circle cx="60" cy="-60" r="26" fill="#5C6E77"/><path d="M60 -60 L70 -128" stroke="#3E5560" stroke-width="8"/></g>')

def sun(x, y, r, c):
    return f'<circle cx="{x}" cy="{y}" r="{r*1.8}" fill="{c}" opacity=".18"/><circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'

def chart_card(x, y, w, h, vals, c="#2E9A78", tgt=None):
    mx, mn = max(vals), min(vals); sx = w / (len(vals) - 1)
    pts = " ".join(f"{x + i*sx:.0f},{y + h - (v - mn) / (mx - mn or 1) * h:.0f}" for i, v in enumerate(vals))
    g = f'<rect x="{x-30}" y="{y-40}" width="{w+60}" height="{h+80}" rx="18" fill="#fff"/>'
    if tgt is not None:
        ty = y + h - (tgt - mn) / (mx - mn or 1) * h; g += f'<line x1="{x}" y1="{ty:.0f}" x2="{x+w}" y2="{ty:.0f}" stroke="#9AA5AB" stroke-width="3" stroke-dasharray="10 8"/>'
    g += f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>'
    lx, ly = pts.split()[-1].split(","); g += f'<circle cx="{lx}" cy="{ly}" r="14" fill="{c}"/>'
    return g

out = {}
# 1 Pommerac A at dawn
out["company/news/images/pommerac-dawn.svg"] = svg(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + sun(1220, 470, 70, "#FCD581") + sea(520, "#1F5E73", "#BFE3EC") + platform(620, 330, 1.1) + boat(1180, 640, 0.55),
                                                     sky("#F7B267", "#FBE3C4"))
# 2 CPF at dusk
out["company/news/images/cpf-dusk.svg"] = svg(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + sun(300, 300, 50, "#FCE38A") + f'<rect y="760" width="{W}" height="140" fill="#4A5A3A"/>' + plant(820, 760, 1.15),
                                              sky("#2C3E63", "#C7708B"))
# 3 Helicopter inspection campaign
out["company/news/images/inspection-campaign.svg"] = svg(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + sea(600, "#2C7A93", "#CFEFF5") + platform(1150, 420, 0.75) + helicopter(480, 260, 1.4) +
                                                         ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r*2}" ry="{r}" fill="#fff" opacity=".85"/>' for x, y, r in [(200, 140, 40), (900, 120, 55), (1350, 200, 35)]), sky("#7EC8E3", "#E6F6FB"))
# 4 Shore base
out["company/news/images/shore-base.svg"] = svg(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + sea(560, "#2C7A93", "#CFEFF5") + f'<rect x="0" y="520" width="{W}" height="60" fill="#8C979D"/><rect x="0" y="580" width="{W}" height="18" fill="#5C6E77"/>' +
                                                boat(760, 640, 1.0, "#2F7FB8") + '<rect x="1200" y="160" width="24" height="380" fill="#F2C14E"/><path d="M1212 170 L900 230 L1212 260" fill="none" stroke="#F2C14E" stroke-width="18"/><path d="M930 230 L930 420" stroke="#333" stroke-width="3"/><rect x="900" y="420" width="60" height="40" fill="#C8402F"/>' +
                                                '<rect x="80" y="330" width="420" height="190" fill="#EDE6D6"/><path d="M60 330 L290 250 L520 330z" fill="#B07A1F"/><rect x="230" y="420" width="120" height="100" fill="#5C6E77"/>' + person(600, 520, 1.1) + person(660, 520, 1.1, "#2F7FB8"), sky("#9AD1E6", "#EEF8FB"))
# 5 Community open day (land lease)
out["company/news/images/community-day.svg"] = svg(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + f'<path d="M0 560 Q400 480 800 560 T1600 540 V900 H0z" fill="#7FA34A"/><path d="M0 640 Q500 590 1000 650 T1600 630 V900 H0z" fill="#6E9A2E"/>' +
                                                    pumpjack(1300, 580, 1.4) + '<path d="M280 500 L520 400 L760 500z" fill="#F4F1EA"/><rect x="300" y="500" width="440" height="140" fill="#F4F1EA" opacity=".9"/><path d="M280 500 L520 400 L760 500" fill="none" stroke="#B5427A" stroke-width="12"/>' +
                                                    ''.join(person(x, 720, s, b, h, hat) for x, s, b, h, hat in [(360, 1.2, "#B5427A", "#5A3825", "#5A3825"), (440, 1.0, "#2F7FB8", "#8A5A3B", "#8A5A3B"), (520, 1.3, "#E07A1F", "#3B2417", "#F2C14E"), (610, 1.1, "#6E9A2E", "#C48A5A", "#C48A5A"), (700, 0.9, "#D6A21E", "#6B4226", "#6B4226"), (800, 1.2, "#7A4FA0", "#4A2E1C", "#4A2E1C")]) +
                                                    ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#3F6E2A"/>' for x, y, r in [(120, 520, 70), (190, 480, 60), (1000, 500, 80), (1080, 530, 60)]), sky("#8FD3F0", "#F2FAFD"))
# 6 Emergency drill (muster and lifeboat)
out["company/news/images/emergency-drill.svg"] = svg(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + sea(660, "#1F5E73", "#BFE3EC") + f'<rect x="0" y="560" width="{W}" height="40" fill="#3E5560"/>' +
                                                     '<rect x="980" y="380" width="420" height="150" rx="70" fill="#E07A1F"/><rect x="1060" y="350" width="260" height="60" rx="20" fill="#E07A1F"/><rect x="1080" y="420" width="220" height="30" rx="8" fill="#F4F1EA"/><path d="M970 360 L970 560 M1410 360 L1410 560" stroke="#C9CED1" stroke-width="14"/>' +
                                                     '<rect x="160" y="300" width="300" height="160" rx="10" fill="#6E9A2E"/><text x="310" y="400" font-family="Arial, sans-serif" font-size="56" font-weight="700" fill="#fff" text-anchor="middle">MUSTER</text><rect x="300" y="460" width="20" height="100" fill="#8C979D"/>' +
                                                     ''.join(person(x, 560, 1.15, "#E07A1F", "#5A3825") for x in (520, 590, 660, 730, 800)), sky("#A6D8EA", "#E9F6FA"))
# 7 ONE goes live (documents and wheel)
cols = ["#0B5563", "#3D4FA1", "#7A4FA0", "#B5427A", "#C8402F", "#E07A1F", "#D6A21E", "#6E9A2E", "#2E9A78", "#2F7FB8"]
wheel = "".join(f'<path d="M{800 + 230*math.cos(a0):.1f} {450 + 230*math.sin(a0):.1f} A230 230 0 0 1 {800 + 230*math.cos(a1):.1f} {450 + 230*math.sin(a1):.1f} L{800 + 120*math.cos(a1):.1f} {450 + 120*math.sin(a1):.1f} A120 120 0 0 0 {800 + 120*math.cos(a0):.1f} {450 + 120*math.sin(a0):.1f}z" fill="{c}"/>'
                for i, c in enumerate(cols) for a0, a1 in [(-math.pi/2 + i*2*math.pi/10 + 0.02, -math.pi/2 + (i+1)*2*math.pi/10 - 0.02)])
docs = "".join(f'<g transform="translate({x},{y}) rotate({r})"><rect width="170" height="220" rx="10" fill="#fff"/><rect x="20" y="24" width="90" height="14" rx="4" fill="{c}"/>' + "".join(f'<rect x="20" y="{60+j*24}" width="{130 - (j%3)*20}" height="8" rx="3" fill="#C9D3D8"/>' for j in range(6)) + '</g>'
               for x, y, r, c in [(170, 260, -8, "#14275E"), (300, 380, 6, "#2648A6"), (1180, 250, 7, "#1D6FA3"), (1300, 390, -5, "#2E8BC9")])
out["company/news/images/one-live.svg"] = svg(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + docs + wheel + '<circle cx="800" cy="450" r="104" fill="#fff"/><text x="800" y="472" font-family="Arial, sans-serif" font-size="64" font-weight="700" fill="#17262E" text-anchor="middle">ONE</text>', sky("#E8F1F3", "#CFE0E5"))
# 8 crane lift (for the Word story; rendered to PNG separately)
out["notes/ONE_Session5_Pack/art/crane-lift.svg"] = svg(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>' + sea(640, "#2C7A93", "#CFEFF5") + f'<rect x="0" y="560" width="{W}" height="40" fill="#3E5560"/>' +
                                                        '<rect x="300" y="200" width="30" height="360" fill="#F2C14E"/><path d="M315 210 L1100 300" stroke="#F2C14E" stroke-width="22"/><path d="M1060 296 L1060 470" stroke="#333" stroke-width="4"/><rect x="990" y="470" width="140" height="80" fill="#2F7FB8"/>' +
                                                        person(760, 560, 1.3, "#E07A1F", "#5A3825") + '<g transform="translate(760,430)"><circle r="46" fill="#C8402F"/><rect x="-26" y="-8" width="52" height="16" rx="4" fill="#fff"/></g>' + person(560, 560, 1.2, "#2F7FB8", "#8A5A3B"), sky("#9AD1E6", "#EEF8FB"))
# highlights
out["data/highlights/images/sce-recovery.svg"] = svg(f'<rect width="{W}" height="{H}" fill="#FDF1E6"/>' + chart_card(300, 260, 1000, 380, [98.5, 96.6, 98.5, 98.5, 93.9, 86.6, 87.7, 91.4, 94.9], "#E07A1F", 98))
out["data/highlights/images/alarm-rate.svg"] = svg(f'<rect width="{W}" height="{H}" fill="#EAF6F2"/>' + chart_card(300, 260, 1000, 380, [9.5, 8.8, 8.1, 7.6, 7.0, 6.2, 5.8, 5.4, 5.5, 5.3, 5.1, 5.0, 5.3, 4.8, 5.2, 4.8, 5.5], "#2E9A78", 6))
out["data/highlights/images/trir-best.svg"] = svg(f'<rect width="{W}" height="{H}" fill="#EAF2F8"/>' + chart_card(300, 260, 1000, 380, [0.71, 0.71, 0.71, 0.71, 0.71, 0.57, 0.56, 0.42, 0.28], "#2F7FB8", 0.5))

n = 0
for rel, s in out.items():
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(s); n += 1
print(f"{n} illustrations written")
