"""ONE Word figure tool: puts vector diagrams and photograph placeholders into ONE
Word documents and numbers every figure and table caption the Word way
(References > Insert Caption: "Figure 1", "Table 1", using SEQ fields).

Rules it follows are in standards/illustrations/ONE_Illustration_Standard.md.
"""
import os, re, copy
from docx import Document
from docx.opc.part import Part
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import parse_xml
from docx.oxml.ns import qn
from xml.sax.saxutils import escape

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
SVG_EXT = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"
FRONT = {"Document control", "Revision history", "Approval and issue", "Document map"}
CAP_RE = re.compile(r"^\s*(Figure|Table)\s+(\d+)\s*[.:\-–—]?\s*(.*)$", re.S)


def ptext(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def pstyle(el):
    s = el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    return s.get(qn("w:val")) if s is not None else "Normal"


def body_items(doc):
    return [el for el in doc.element.body.iterchildren() if el.tag in (qn("w:p"), qn("w:tbl"))]


def find(doc, contains, style=None, nth=0, kind="p"):
    """Find a body paragraph (or table, kind='tbl') whose text contains a phrase."""
    hits = []
    for el in body_items(doc):
        if kind == "p" and el.tag != qn("w:p"): continue
        if kind == "tbl" and el.tag != qn("w:tbl"): continue
        if contains in re.sub(r"\s+", " ", ptext(el)) and (style is None or pstyle(el).replace(" ", "").replace(".", "").lower().startswith(style.lower())):
            hits.append(el)
    if len(hits) <= nth: raise LookupError(f"anchor not found: {contains!r}")
    return hits[nth]


def text_width_emu(doc):
    s = doc.sections[-1]
    return int(s.page_width - s.left_margin - s.right_margin)


def _next_docpr(doc):
    ids = [int(x.get("id")) for x in doc.element.body.iter(qn("wp:docPr")) if (x.get("id") or "").isdigit()]
    return max(ids + [1000]) + 1


def _svg_size(svg):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    return float(m.group(1)), float(m.group(2))


def _picture_paragraph(doc, png_path, svg_path, name, alt, width_emu=None):
    svg = open(svg_path, encoding="utf-8").read()
    vw, vh = _svg_size(svg)
    cx = width_emu or text_width_emu(doc); cy = int(cx * vh / vw)
    rid_png, _ = doc.part.get_or_add_image(png_path)
    pkg = doc.part.package
    partname = pkg.next_partname("/word/media/image%d.svg")
    rid_svg = doc.part.relate_to(Part(partname, "image/svg+xml", svg.encode("utf-8"), pkg), RT.IMAGE)
    pid = _next_docpr(doc)
    xml = (f'<w:p {NS}><w:pPr><w:keepNext/><w:spacing w:before="160" w:after="0"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
           f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
           f'<wp:docPr id="{pid}" name="{escape(name)}" descr="{escape(alt, {chr(34): "&quot;"})}"/>'
           f'<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
           f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
           f'<pic:nvPicPr><pic:cNvPr id="{pid}" name="{escape(name)}.svg"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="{rid_png}"><a:extLst><a:ext uri="{SVG_EXT}">'
           f'<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="{rid_svg}"/></a:ext></a:extLst></a:blip>'
           f'<a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
           f'</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
    return parse_xml(xml)


def caption(kind, text, num=0, keep_next=False):
    kn = "<w:keepNext/>" if keep_next else ""
    return parse_xml(
        f'<w:p {NS}><w:pPr><w:pStyle w:val="Caption"/>{kn}</w:pPr>'
        f'<w:r><w:t xml:space="preserve">{kind} </w:t></w:r>'
        f'<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> SEQ {kind} \\* ARABIC </w:instrText></w:r>'
        f'<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>{num}</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>'
        f'<w:r><w:t xml:space="preserve">. {escape(text)}</w:t></w:r></w:p>')


def add_figure(doc, anchor, svg_path, png_path, caption_text, alt, name):
    """Vector diagram at full text width, caption below, after the anchor paragraph or table."""
    pic = _picture_paragraph(doc, png_path, svg_path, name, alt)
    cap = caption("Figure", caption_text)
    anchor.addnext(pic); pic.addnext(cap)
    return cap


def add_placeholder(doc, anchor, image_id, svg_path, png_path, caption_text, alt):
    """Standard photograph placeholder, named with its IMAGE-NNNN id so the portal can swap the photo in."""
    return add_figure(doc, anchor, svg_path, png_path, caption_text, alt, image_id)


def _is_seq(p, kind=None):
    for it in p.iter(qn("w:instrText")):
        if "SEQ" in (it.text or "") and (kind is None or f"SEQ {kind}" in it.text): return True
    for f in p.iter(qn("w:fldSimple")):
        if "SEQ" in (f.get(qn("w:instr")) or "") and (kind is None or kind in f.get(qn("w:instr"))): return True
    return False


def _clean_heading(t):
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"^Appendix\s+[A-Z]{1,2}\s*[—–\-:]\s*", "", t)
    t = re.sub(r"^(\d+|[A-Z]{1,2}\.\d+)(\.\d+)*\s+", "", t)
    return t[:1].upper() + t[1:]


def _lc(s):
    s = s.strip().rstrip(":")
    return s if len(s) > 1 and s[1].isupper() else s[:1].lower() + s[1:]


def number_all(doc, table_captions=True):
    """Caption every content table (above it), turn plain 'Figure n.' lines into SEQ captions,
    then number all figures and tables in document order. Returns (figures, tables, references changed)."""
    items = body_items(doc)
    # 1 convert existing plain captions to SEQ captions
    for el in items:
        if el.tag != qn("w:p") or _is_seq(el): continue
        t = ptext(el); m = CAP_RE.match(t)
        if m and len(t) < 260 and (pstyle(el) == "Caption" or el.getprevious() is not None and el.getprevious().find(".//" + qn("w:drawing")) is not None):
            new = caption(m.group(1), m.group(3).strip().rstrip(".") + ".", int(m.group(2)))
            # keep text without double full stop
            new_t = list(new.iter(qn("w:t")))[-1]; new_t.text = ". " + m.group(3).strip()
            el.addprevious(new); el.getparent().remove(el)
    # 2 table captions
    if table_captions:
        items = body_items(doc); heading = None; front = True; counts = {}; plan = []
        for el in items:
            if el.tag == qn("w:p"):
                st = pstyle(el)
                if re.match(r"Heading[123]$", st):
                    heading = ptext(el).strip(); front = heading in FRONT
                continue
            rows = el.findall(qn("w:tr"))
            if heading is None or front or len(rows) < 2: continue
            cells = rows[0].findall(qn("w:tc"))
            if len(cells) < 2: continue
            prev = el.getprevious()
            if prev is not None and prev.tag == qn("w:p") and _is_seq(prev, "Table"): continue
            hdr = [re.sub(r"\s+", " ", ptext(c)).strip() for c in cells]; hdr = [h for h in hdr if h]
            counts[heading] = counts.get(heading, 0) + 1
            plan.append((el, heading, hdr))
        for el, heading, hdr in plan:
            title = _clean_heading(heading)
            if counts[heading] > 1 and len(hdr) >= 2:
                title = f"{title}: {_lc(hdr[0])} and {_lc(hdr[1])}"
            cap = caption("Table", title, keep_next=True)
            el.addprevious(cap)
    # 3 renumber in order and fix text references
    nums = {"Figure": 0, "Table": 0}; remap = {"Figure": {}, "Table": {}}
    for el in body_items(doc):
        if el.tag != qn("w:p"): continue
        for kind in ("Figure", "Table"):
            if _is_seq(el, kind):
                nums[kind] += 1
                runs = list(el.iter(qn("w:r"))); in_res = False
                for r in runs:
                    fc = r.find(qn("w:fldChar"))
                    if fc is not None:
                        in_res = fc.get(qn("w:fldCharType")) == "separate"; continue
                    if in_res:
                        t = r.find(qn("w:t"))
                        if t is not None:
                            try: old = int(t.text)
                            except Exception: old = None
                            if old and old not in remap[kind]: remap[kind][old] = nums[kind]
                            t.text = str(nums[kind]); in_res = False
    changed = 0
    for el in doc.element.body.iter(qn("w:t")):
        p = el
        while p is not None and p.tag != qn("w:p"): p = p.getparent()
        if p is None or _is_seq(p): continue
        def sub(m):
            k, n = m.group(1), int(m.group(2)); new = remap[k].get(n, n)
            return f"{k} {new}"
        new = re.sub(r"\b(Figure|Table) (\d+)\b", sub, el.text or "")
        if new != el.text: el.text = new; changed += 1
    return nums["Figure"], nums["Table"], changed
