"""ONE diagram kit: draws ONE-styled vector diagrams (SVG) from the theme in
standards/illustrations/one-diagram-theme.json.

Every figure script in standards/illustrations/figures/ uses this kit, so a change
to the theme file restyles every diagram the next time the scripts run.
"""
import json, os, subprocess
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = json.load(open(os.path.join(HERE, "..", "one-diagram-theme.json"), encoding="utf-8"))
T = THEME
INK = T["ink"]; BR = T["brand"]; EL = T["elements"]; FN = T["functions"]; RK = T["risk"]; ST = T["status"]; SEQ = T["sequence"]
FONT = T["font"]["family"]; FS = T["font"]["label"]; FSS = T["font"]["small"]; FSH = T["font"]["heading"]
W = T["canvas"]["width"]; R = T["shapes"]["corner_radius"]


def tint(hexc, f):
    """Mix a colour with white. f=0 gives the colour, f=1 gives white."""
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % tuple(round(c + (255 - c) * f) for c in (r, g, b))


def text_fg(hexc):
    """White text on dark fills, ink on light fills."""
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#FFFFFF" if (0.299 * r + 0.587 * g + 0.114 * b) < 165 else INK["ink"]


def wrap(s, width, size, bold=False):
    """Wrap text to fit a width in canvas units (approximate sans-serif metrics)."""
    if not s: return []
    per = max(4, int(width / (size * (0.63 if bold else 0.57))))
    out = []
    for para in str(s).split("\n"):
        line = ""
        for w in para.split():
            if line and len(line) + 1 + len(w) > per: out.append(line); line = w
            else: line = (line + " " + w).strip()
        out.append(line)
    return out


class Svg:
    def __init__(self, h, w=W, bg=None):
        self.w, self.h, self.items = w, h, []
        if bg: self.rect(0, 0, w, h, bg, rx=0)

    # ---- primitives ----
    def raw(self, s): self.items.append(s); return self

    def rect(self, x, y, w, h, fill, stroke=None, sw=2, rx=R, dash=None, opacity=None):
        a = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        if dash: a += f' stroke-dasharray="{dash}"'
        if opacity is not None: a += f' fill-opacity="{opacity}"'
        return self.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{a}/>')

    def circle(self, cx, cy, r, fill, stroke=None, sw=2):
        a = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        return self.raw(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{a}/>')

    def poly(self, pts, fill, stroke=None, sw=2):
        a = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        return self.raw(f'<polygon points="{p}" fill="{fill}"{a}/>')

    def path(self, d, fill="none", stroke=None, sw=2, dash=None):
        a = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
        if dash: a += f' stroke-dasharray="{dash}"'
        return self.raw(f'<path d="{d}" fill="{fill}"{a}/>')

    def text(self, x, y, s, size=FS, fill=None, weight=400, anchor="middle", italic=False):
        fill = fill or INK["ink"]; st = ' font-style="italic"' if italic else ""
        return self.raw(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{st}>{escape(str(s))}</text>')

    def lines(self, x, y, lines, size=FS, fill=None, weight=400, anchor="middle", lh=1.25, italic=False):
        for i, ln in enumerate(lines): self.text(x, y + i * size * lh, ln, size, fill, weight, anchor, italic)
        return self

    def block(self, cx, cy, s, width, size=FS, fill=None, weight=400, lh=1.25, anchor="middle"):
        """Wrapped text block centred vertically on cy."""
        ls = wrap(s, width, size, weight >= 600); top = cy - (len(ls) - 1) * size * lh / 2 + size * 0.35
        return self.lines(cx, top, ls, size, fill, weight, anchor, lh)

    # ---- connectors ----
    def arrow(self, pts, colour=None, sw=4, head=16, dash=None, start_head=False):
        colour = colour or INK["ink2"]
        d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        # stop the line short of the arrow head
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        import math
        L = math.hypot(x2 - x1, y2 - y1) or 1; ux, uy = (x2 - x1) / L, (y2 - y1) / L
        short = pts[:-1] + [(x2 - ux * head * 0.8, y2 - uy * head * 0.8)]
        d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in short)
        self.path(d, stroke=colour, sw=sw, dash=dash)
        self._head(x2, y2, ux, uy, colour, head)
        if start_head:
            (a1, b1), (a2, b2) = pts[1], pts[0]; L2 = math.hypot(a2 - a1, b2 - b1) or 1
            self._head(a2, b2, (a2 - a1) / L2, (b2 - b1) / L2, colour, head)
        return self

    def _head(self, x, y, ux, uy, colour, head):
        px, py = -uy, ux
        self.poly([(x, y), (x - ux * head * 1.6 + px * head * 0.75, y - uy * head * 1.6 + py * head * 0.75),
                   (x - ux * head * 1.6 - px * head * 0.75, y - uy * head * 1.6 - py * head * 0.75)], colour)

    def line(self, x1, y1, x2, y2, colour=None, sw=2, dash=None):
        return self.path(f"M {x1:.1f} {y1:.1f} L {x2:.1f} {y2:.1f}", stroke=colour or INK["line"], sw=sw, dash=dash)

    # ---- composite shapes ----
    def box(self, x, y, w, h, title, sub=None, fill=None, fg=None, size=FS, subsize=FSS, stroke=None, rx=R, weight=700, align="middle"):
        fill = fill or BR["teal"]; fg = fg or text_fg(fill)
        self.rect(x, y, w, h, fill, stroke=stroke, rx=rx)
        tl = wrap(title, w - 36, size, weight >= 600); sl = wrap(sub, w - 36, subsize) if sub else []
        th = len(tl) * size * 1.2 + (len(sl) * subsize * 1.25 + 10 if sl else 0)
        ty = y + h / 2 - th / 2 + size * 0.9
        tx = x + w / 2 if align == "middle" else x + 22
        self.lines(tx, ty, tl, size, fg, weight, align if align == "middle" else "start", 1.2)
        if sl: self.lines(tx, ty + len(tl) * size * 1.2 + 4, sl, subsize, fg, 400, align if align == "middle" else "start", 1.25)
        return self

    def card(self, x, y, w, h, title, body, colour, size=FSS, hsize=FSS + 2, hh=None):
        """White card with a coloured header band (hh fixes the band height so a row of cards lines up)."""
        tl = wrap(title, w - 24, hsize, True); hh = hh or 30 + len(tl) * hsize * 1.2
        self.rect(x, y, w, h, INK["panel"], stroke=INK["line"], sw=2)
        self.rect(x, y, w, hh, colour, rx=R); self.rect(x, y + hh - 28, w, 28, colour, rx=0)
        self.block(x + w / 2, y + hh / 2, title, w - 24, hsize, text_fg(colour), 700)
        self.block(x + w / 2, y + hh + (h - hh) / 2, body, w - 36, size, INK["ink"])
        return self

    def diamond(self, cx, cy, w, h, label, fill=None, size=FSS):
        fill = fill or BR["accent"]
        self.poly([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)], fill)
        return self.block(cx, cy, label, w * 0.62, size, text_fg(fill), 700)

    def chevron(self, x, y, w, h, label, fill, first=False, size=FS, sub=None):
        n = h * 0.32
        pts = [(x, y), (x + w - n, y), (x + w, y + h / 2), (x + w - n, y + h), (x, y + h)]
        if not first: pts.append((x + n, y + h / 2))
        self.poly(pts, fill)
        cx = x + (w + (n if not first else 0)) / 2 - n / 2 + (n / 2 if not first else 0) / 2
        if sub:
            self.block(cx, y + h * 0.38, label, w - 2 * n - 10, size, text_fg(fill), 700)
            self.block(cx, y + h * 0.72, sub, w - 2 * n - 10, FSS - 2, text_fg(fill), 400)
        else:
            self.block(cx, y + h / 2, label, w - 2 * n - 10, size, text_fg(fill), 700)
        return self

    def pill(self, x, y, w, h, label, fill, size=FSS, fg=None):
        self.rect(x, y, w, h, fill, rx=h / 2)
        return self.block(x + w / 2, y + h / 2, label, w - 20, size, fg or text_fg(fill), 700)

    def num(self, cx, cy, n, fill=None, r=24):
        fill = fill or BR["accent"]
        self.circle(cx, cy, r, fill)
        return self.text(cx, cy + r * 0.38, n, int(r * 1.05), text_fg(fill), 700)

    def legend(self, x, y, items, size=FSS, gap=36):
        """items: list of (colour, label); drawn in one row from x."""
        for c, lab in items:
            self.rect(x, y - size * 0.8, size, size, c, rx=4)
            self.text(x + size + 10, y, lab, size, INK["ink2"], 400, "start")
            x += size + 10 + len(lab) * size * 0.56 + gap
        return self

    # ---- output ----
    def svg(self, title=""):
        t = f"<title>{escape(title)}</title>" if title else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}">'
                f'{t}{"".join(self.items)}</svg>')

    def save(self, path, title=""):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f: f.write(self.svg(title))
        return path


def to_png(svg_path, png_path, width=600):
    """Small raster copy that Word keeps only as a fallback for readers that cannot show SVG.
    Kept small on purpose (600 px, 64 colours): the SVG is the figure."""
    subprocess.run(["rsvg-convert", "-w", str(width), "-b", "#FFFFFF", "-o", png_path, svg_path], check=True)
    try:
        from PIL import Image
        Image.open(png_path).convert("RGB").quantize(64).save(png_path, optimize=True)
    except ImportError:
        pass
    return png_path


def placeholder(image_id, aspect=(16, 9)):
    """The standard ONE photograph placeholder: one plain design for every photo slot."""
    h = round(W * aspect[1] / aspect[0])
    s = Svg(h)
    s.rect(4, 4, W - 8, h - 8, "#F3F5F6", stroke="#A8B5BB", sw=4, rx=18, dash="18 12")
    cx, cy = W / 2, h / 2 - 70
    # simple picture glyph: frame, sun, hills
    s.rect(cx - 110, cy - 80, 220, 160, "#FFFFFF", stroke="#A8B5BB", sw=6, rx=14)
    s.circle(cx + 45, cy - 30, 20, "#C9D3D7")
    s.poly([(cx - 95, cy + 66), (cx - 30, cy - 10), (cx + 20, cy + 40), (cx + 50, cy + 12), (cx + 95, cy + 66)], "#C9D3D7")
    s.text(cx, cy + 160, "Photograph to be inserted", 44, "#57656C", 700)
    s.text(cx, cy + 218, image_id, 40, "#7D8D95", 400)
    s.text(cx, cy + 262, "See finals/images/image_register.csv", 26, "#A8B5BB", 400)
    return s
