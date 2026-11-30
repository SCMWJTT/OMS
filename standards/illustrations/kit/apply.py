"""Put diagrams and photograph placeholders into the ONE Word documents and number
every figure and table.

    python standards/illustrations/kit/apply.py SOURCE_FOLDER OUT_FOLDER

SOURCE_FOLDER holds the Word files as they were before illustration (for example a copy of
finals/ taken from git). OUT_FOLDER receives the illustrated files. Running it again from the
same source gives the same result, so a diagram can be redrawn and re-applied at any time.

Reads:
  standards/illustrations/figures/<DOCUMENT-ID>.py   diagrams for that document (FIGS list)
  finals/images/image_register.csv                   photograph slots (IMAGE-NNNN)
Writes:
  standards/illustrations/figures/svg/<DOCUMENT-ID>/<name>.svg   the vector source of each diagram
"""
import csv, glob, importlib.util, os, re, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import one_svg as K
import one_word as WD
from docx import Document

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FIGDIR = os.path.join(ROOT, "standards", "illustrations", "figures")
REG = os.path.join(ROOT, "finals", "images", "image_register.csv")


def load_figs(doc_id):
    p = os.path.join(FIGDIR, doc_id + ".py")
    if not os.path.exists(p): return []
    spec = importlib.util.spec_from_file_location(doc_id.replace("-", "_"), p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.FIGS


def anchor_el(doc, anchor):
    text, where = anchor[0], anchor[1]; kind = anchor[2] if len(anchor) > 2 else "p"
    el = WD.find(doc, text, kind=kind)
    if where == "before":
        prev = el.getprevious()
        if prev is None: raise LookupError(f"nothing before {text!r}")
        return prev
    return el


def main(src, out):
    os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp()
    reg = list(csv.DictReader(open(REG, encoding="utf-8-sig"))) if os.path.exists(REG) else []
    tot = {"docs": 0, "figs": 0, "photos": 0, "fail": 0}
    for f in sorted(glob.glob(os.path.join(src, "*.docx"))):
        name = os.path.basename(f); doc_id = "-".join(name.split("_")[0].split("-")[:4])
        doc = Document(f); added = []; photos = 0
        for fig in load_figs(doc_id):
            svg = os.path.join(FIGDIR, "svg", doc_id, fig["name"] + ".svg"); png = os.path.join(tmp, fig["name"] + ".png")
            fig["draw"]().save(svg, fig["caption"]); K.to_png(svg, png)
            try:
                WD.add_figure(doc, anchor_el(doc, fig["anchor"]), svg, png, fig["caption"], fig["alt"], fig["name"]); added.append(fig["name"])
            except LookupError as e: print(f"  !! {doc_id} {fig['name']}: {e}"); tot["fail"] += 1
        for r in [r for r in reg if r["doc_id"] == doc_id]:
            svg = os.path.join(tmp, r["image_id"] + ".svg"); png = os.path.join(tmp, r["image_id"] + ".png")
            K.placeholder(r["image_id"]).save(svg, r["image_id"]); K.to_png(svg, png, 480)
            try:
                WD.add_placeholder(doc, anchor_el(doc, (r["anchor_text"], r["position"])), r["image_id"], svg, png, r["caption"], r["alt"]); photos += 1
            except LookupError as e: print(f"  !! {doc_id} {r['image_id']}: {e}"); tot["fail"] += 1
        nf, nt, refs = WD.number_all(doc)
        doc.save(os.path.join(out, name))
        tot["docs"] += 1; tot["figs"] += len(added); tot["photos"] += photos
        print(f"{doc_id:16} diagrams added {len(added)}, photo slots {photos}; now Figures 1-{nf}, Tables 1-{nt}; text references renumbered {refs}")
    print(f"\nDone: {tot['docs']} documents, {tot['figs']} diagrams added, {tot['photos']} photo slots, {tot['fail']} not placed")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
