#!/usr/bin/env node
/* ONE Portal build: reads the repository (Word documents, registers, people, protocol) and writes
 *   portal/dist/one-data.json   the data the portal draws from
 *   portal/dist/index.html      the portal, self-contained (data, styles and script inlined) — opens by double-click or on any web server
 * The changeable data (registers, KPIs, highlights, news) comes from the active pack named in one.config.json (packs/<pack>/).
 * Usage: node portal/build/build.js [repo-root]
 * Nothing in the portal is typed in by hand: change a document or register, rebuild, and every view follows. */
const fs = require("fs"), path = require("path");
const ROOT = path.resolve(process.argv[2] || path.join(__dirname, "..", ".."));
const A = require(path.join(ROOT, "protocol/engine/one-audit.js"));
const JSZip = require("jszip");
const PK = require("./packs.js");
const OUT = path.join(ROOT, "portal/dist");
const PICS = { found: 0, shown: 0, skipped: 0, unsupported: 0, docs: new Set() };

const P = JSON.parse(fs.readFileSync(path.join(ROOT, "protocol/one-protocol.json"), "utf8"));
const dec = (s) => (s || "").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, "&");
const txt = (x) => dec(((x.replace(/<w:tab\/>/g, " ").match(/<w:t(?:\s[^>]*)?>[^<]*<\/w:t>/g)) || []).map((t) => t.replace(/<[^>]+>/g, "")).join("")).replace(/\s+/g, " ").trim();
const SMAP = new Map(); for (const s of P.styles) { SMAP.set(s.id, s); for (const a of s.aliases || []) SMAP.set(a, s); }
const KIND = { "ODS.Requirement": "req", "ODS.Responsibility": "resp", "ODS.ApprovalRequirement": "appr", "ODS.RecordRequirement": "rec",
  "ODS.RiskControl": "ctl", "ODS.Warning": "warn", "ODS.Note": "note", "ODS.PerformanceIndicator": "kpi", "ODS.DocumentReference": "ref",
  "ODS.ExternalStandard": "ext", "ODS.ProcedureStep": "step", "ODS.Definition": "def", "ODS.Example": "note", "ListBullet": "li", "Caption": "cap" };
const SKIP = /^(ONEBrand|ONESectionLabel|ONECoverCaption|ONEMetadata|DocumentKicker|ONEPullQuote|ONEQuoteBy)$/;
const FRONT = new Set(["Document control", "Revision history", "Approval and issue", "Document map"]);
const CID = new RegExp(P.control_id.pattern, "g"), REF = new RegExp(P.numbering.reference, "g");
const csv = (f) => { const p = path.join(ROOT, f); return fs.existsSync(p) ? A.parseCsv(fs.readFileSync(p, "utf8")) : []; };

async function readDoc(file, folder) {
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const xml = (await zip.file("word/document.xml").async("string")).replace(/<w:txbxContent>[\s\S]*?<\/w:txbxContent>/g, "");
  const cp = (await zip.file("docProps/custom.xml")?.async("string")) || "";
  const rels = {}; for (const m of ((await zip.file("word/_rels/document.xml.rels")?.async("string")) || "").matchAll(/<Relationship\b[^>]*>/g)) { const i = (m[0].match(/Id="([^"]+)"/) || [])[1], t = (m[0].match(/Target="([^"]+)"/) || [])[1]; if (i && t) rels[i] = t; }
  let npic = 0;
  const props = {}; for (const m of cp.matchAll(/name="ODS\.([^"]+)"[^>]*>\s*<vt:\w+>([^<]*)</g)) props[m[1]] = dec(m[2]).trim();
  const meta = {}; for (const m of xml.matchAll(/<w:tag w:val="ODS\.Meta\.([^"]+)"\/>[\s\S]*?<w:sdtContent>([\s\S]*?)<\/w:sdtContent>/g)) if (!meta[m[1]]) meta[m[1]] = txt(m[2]);
  const doc = { id: props.DocumentId || meta.DocumentID, title: props.Title || meta.Title, type: props.DocumentType, level: (props.Level || "").replace(/\D/g, ""),
    revision: props.Revision, status: props.Status, issued: props.IssueDate, effective: props.EffectiveDate, owner: props.DocumentOwner, author: props.Author,
    approver: props.Approver, custodian: props.Custodian, reviewers: props.Reviewer, endorser: props.Endorser, func: props.PrimaryFunction,
    tags: (props.TitleOMSTags || "").split(",").map((s) => s.trim()).filter(Boolean), parent: props.Parent || "", applies: props.Applicability,
    framework: props.Framework, folder, file: `${folder}/${path.basename(file)}`, subtitle: "", sections: [], revisions: [] };
  doc.system = (doc.id || "").split("-")[1]; doc.typeCode = (doc.id || "").split("-")[2];
  // walk paragraphs and top-level tables in order
  const re = /<w:tbl>[\s\S]*?<\/w:tbl>|<w:p(?=[\s>])[^>]*>[\s\S]*?<\/w:p>/g; let m, sec = null, pendingTag = false, inFront = false, seenTitle = false;
  const newSec = (title, level, bm) => { sec = { bm, title, level, tags: [], blocks: [] }; doc.sections.push(sec); pendingTag = true; };
  // nested tables: collapse inner tables first by matching outermost with a counter
  const tokens = []; { const t = /<w:tbl>|<\/w:tbl>/g; let depth = 0, start = 0, last = 0, mm;
    while ((mm = t.exec(xml))) { if (mm[0] === "<w:tbl>") { if (depth === 0) { tokens.push(["x", xml.slice(last, mm.index)]); start = mm.index; } depth++; }
      else { depth--; if (depth === 0) { tokens.push(["t", xml.slice(start, mm.index + 8)]); last = mm.index + 8; } } }
    tokens.push(["x", xml.slice(last)]); }
  for (const [kind, chunk] of tokens) {
    if (kind === "t") {
      const rows = [...chunk.matchAll(/<w:tr[\s>][\s\S]*?<\/w:tr>/g)].map((r) => [...r[0].matchAll(/<w:tc>[\s\S]*?<\/w:tc>/g)].map((c) => txt(c[0])));
      if (rows.length && rows[0][0] === "Revision" && rows[0][1] === "Date") doc.revisions = rows.slice(1).map((r) => ({ rev: r[0], date: r[1], text: r[2] }));
      if (sec && !inFront && rows.length) sec.blocks.push({ k: "table", rows });
      continue;
    }
    for (const pm of chunk.matchAll(/<w:p(?=[\s>])[^>]*>[\s\S]*?<\/w:p>/g)) {
      const p = pm[0], raw = (p.match(/<w:pStyle w:val="([^"]+)"/) || [])[1] || "Normal", st = SMAP.get(raw), sid = st ? st.id : raw, t = txt(p);
      // pictures: taken straight out of the Word file at every build (DrawingML and older VML pictures); nothing to extract by hand
      // a vector diagram is stored as SVG with a small PNG copy for old readers: use the SVG (ONE Illustration Standard)
      const rids = [...p.matchAll(/<a:blip\b[^>]*r:embed="([^"]+)"[^>]*?(?:\/>|>([\s\S]*?)<\/a:blip>)/g), ...p.matchAll(/<v:imagedata\b[^>]*r:id="([^"]+)"/g)]
        .map((x) => ((x[2] || "").match(/<asvg:svgBlip\b[^>]*r:embed="([^"]+)"/) || [])[1] || x[1]);
      const isChart = /<c:chart\b|<dgm:relIds\b|<wpg:wgp\b|<wps:wsp\b/.test(p);
      if (rids.length || isChart) {
        PICS.found += rids.length || 1;
        if (!sec || inFront || !seenTitle) PICS.skipped += rids.length || 1;
        else {
          PICS.docs.add(doc.id);
          for (const rid of rids) { const tgt = rels[rid]; const zf = tgt && zip.file("word/" + tgt.replace(/^\.?\//, "")); if (!zf) continue;
            const alt = dec((p.match(/<wp:docPr\b[^>]*descr="([^"]*)"/) || [])[1] || (p.match(/<wp:docPr\b[^>]*title="([^"]*)"/) || [])[1] || "");
            // photograph slots: a placeholder named IMAGE-NNNN is replaced by finals/images/IMAGE-NNNN.jpg (or .png/.webp) when that file exists
            const slot = ((p.match(/<wp:docPr\b[^>]*name="(IMAGE-\d{4})"/) || [])[1]) || "";
            const photo = slot && [".jpg", ".jpeg", ".png", ".webp"].map((e) => path.join(ROOT, "finals/images", slot + e)).find((x) => fs.existsSync(x));
            if (slot) PICS[photo ? "photos" : "slots"] = (PICS[photo ? "photos" : "slots"] || 0) + 1;
            const pic = photo ? await PK.savePicture(fs.readFileSync(photo), path.extname(photo), path.join(OUT, "media/docs", doc.id), `fig${++npic}`, `media/docs/${doc.id}`)
              : await PK.savePicture(Buffer.from(await zf.async("uint8array")), path.extname(tgt), path.join(OUT, "media/docs", doc.id), `fig${++npic}`, `media/docs/${doc.id}`);
            if (pic.unsupported) PICS.unsupported++; else PICS.shown++;
            sec.blocks.push({ k: "img", t: "", alt, ...(pic.unsupported ? { na: pic.ext } : { src: pic.src, w: pic.w, h: pic.h }) }); }
          if (!rids.length) { PICS.unsupported++; sec.blocks.push({ k: "img", t: "", alt: "Word drawing or chart", na: "drawing" }); }
        }
      }
      if (!t) continue;
      if (SKIP.test(raw)) continue;
      if (sid === "Title") { seenTitle = true; continue; }
      if (sid === "DocumentSubTitle") { doc.subtitle = t; continue; }
      if (/^Heading[123]$/.test(sid)) {
        const bm = (p.match(/<w:bookmarkStart[^>]*w:name="([^"_][^"]*)"/) || [])[1] || "";
        inFront = FRONT.has(t); newSec(t, +sid.slice(-1), bm); continue;
      }
      if (sid === "ODSTagLine") {
        const cc = (p.match(/<w:tag w:val="ODS\.OMSTags@[^"]*"\/>[\s\S]*?<w:sdtContent>([\s\S]*?)<\/w:sdtContent>/) || [])[1];
        const tags = (cc ? txt(cc) : t.replace(/^OMS\s*/, "")).split(",").map((s) => s.trim()).filter(Boolean);
        if (pendingTag && sec) sec.tags = tags; pendingTag = false; continue;
      }
      pendingTag = false;
      if (!sec || inFront || !seenTitle) continue;
      const b = { k: KIND[sid] || "p", t };
      const ids = [...new Set([...p.matchAll(/<w:tag w:val="ODS\.Control@([^"]+)"/g)].map((x) => x[1]))]; if (ids.length) b.c = ids;
      const refs = [...new Set([...t.matchAll(REF)].map((x) => x[0].split(/\s*§/)[0]))].filter((x) => x !== doc.id); if (refs.length) b.r = refs;
      sec.blocks.push(b);
    }
  }
  doc.sections = doc.sections.filter((s) => !FRONT.has(s.title));
  // captions: a Caption line labels the table or picture next to it (tables: usually above; pictures: usually below). Indexes stay as they are.
  for (const s of doc.sections) s.blocks.forEach((b, i) => { if (b.k !== "cap") return; const nx = s.blocks[i + 1], pv = s.blocks[i - 1];
    const fig = (x) => x && (x.k === "table" || x.k === "img") && !x.cap;
    const tgt = pv && pv.k === "img" && fig(pv) ? pv : fig(nx) ? nx : fig(pv) ? pv : null; if (tgt) { tgt.cap = b.t; b.hid = 1; } });
  return doc;
}

(async () => {
  fs.rmSync(path.join(OUT, "media/docs"), { recursive: true, force: true }); // pictures are re-taken from the Word files at every build
  const docs = [];
  for (const folder of ["finals", "manuals"]) {
    const dir = path.join(ROOT, folder); if (!fs.existsSync(dir)) continue;
    for (const f of fs.readdirSync(dir).sort()) if (/\.docx$/i.test(f) && !f.startsWith("~$")) docs.push(await readDoc(path.join(dir, f), folder));
  }
  // gateway results from the shared checker
  const people = A.peopleFromCsv(fs.readFileSync(path.join(ROOT, P.people.source), "utf8"), P);
  const files = []; for (const folder of ["finals", "manuals"]) for (const f of fs.readdirSync(path.join(ROOT, folder))) if (/\.docx$/i.test(f)) files.push({ name: f, folder, bytes: fs.readFileSync(path.join(ROOT, folder, f)) });
  const audit = await A.auditSet(files, { protocol: P, people });
  const gate = {}; for (const r of audit.results) gate[r.facts.docId] = { outcome: r.outcome, errors: r.counts.errors, warnings: r.counts.warnings, format: r.facts.format, legacy: r.facts.legacy,
    findings: r.findings.map((f) => ({ rule: f.rule, sev: f.severity, fix: f.fix, msg: f.msg })) };
  // people (compact)
  const ppl = csv(P.people.source).map((r) => ({ id: r["Employee ID"], n: r["Full Name"], t: r["Job Title"], f: r["Function"], d: r["Department"], g: r["Grade"].slice(0, 2),
    to: r["Reports To (ID)"], dl: r["Dotted Line To (ID)"], dlp: r["Dotted Line Purpose"], disc: r["Discipline"], role: r["OMS Role"], loc: r["Work Location"],
    r: r["Role ID"] || "", s: r["Site"] || "", st: r["Status"] || "Active", left: r["Left Date"] || "", hire: r["Hire Date"], em: r["Email"], fc: r["Function Code"],
    q: [r["Base Degree"], r["Institution"], r["Postgraduate / Professional"]].filter(Boolean).join("; ") }));
  // the organisational dimension: editable CSV files in company/org
  const company = { roles: csv("company/org/roles.csv"), omsRoles: csv("company/org/oms_roles.csv"), sites: csv("company/org/sites.csv"), functions: csv("company/org/functions.csv"),
    links: csv("company/org/function_links.csv"), changes: csv("company/org/staff_changes.csv"),
    profile: fs.existsSync(path.join(ROOT, "company/ACE_Company_Profile.md")) ? fs.readFileSync(path.join(ROOT, "company/ACE_Company_Profile.md"), "utf8") : "" };
  // the data layer: everything that changes from one company reality to another lives in a pack (packs/<pack>/).
  // Every pack is built; the page carries the shared data and fetches the chosen pack's data (portal/dist/packs/<pack>/data.json).
  const processes = []; const pdir = path.join(ROOT, "processes");
  if (fs.existsSync(pdir)) for (const f of fs.readdirSync(pdir)) if (f.endsWith(".json")) processes.push(JSON.parse(fs.readFileSync(path.join(pdir, f), "utf8")));
  fs.rmSync(path.join(OUT, "packs"), { recursive: true, force: true }); fs.rmSync(path.join(OUT, "media/news"), { recursive: true, force: true }); fs.rmSync(path.join(OUT, "media/highlights"), { recursive: true, force: true });
  const reports = []; const packList = []; let first = null; const sizes = [];
  async function buildPack(id) {
    const PACK = PK.activePack(ROOT, id); const pout = path.join(OUT, "packs", PACK.id);
    const reg = {}; for (const f of fs.readdirSync(path.join(PACK.dir, "registers"))) if (f.endsWith(".csv")) reg[f.replace(".csv", "")] = csv(`${PACK.rel}registers/${f}`);
    const ctx = { tags: new Set(P.expectations.map((e) => e.id)), sites: new Set(["ACE", ...(Array.isArray(P.sites) ? P.sites : Object.keys(P.sites))]), known: {} };
    const kpi = PK.readKpis(PACK.dir, ctx); if (kpi) Object.assign(reg, PK.kpiRegisters(kpi));
    ctx.known = { KPI: new Set(kpi ? kpi.defs.map((d) => d.kpi_id) : []), DOC: new Set(docs.map((d) => d.id)), EV: new Set((reg["INC-REG-001_events"] || []).map((e) => e.event_id)),
      CI: new Set((reg["CI-REG-001"] || []).map((c) => c.ci_id)), RISK: new Set((reg["RSK-REG-001"] || []).map((r) => r.risk_id)), PERSON: new Set(ppl.map((p) => p.id)),
      PRS: new Set([...(reg["BPM-REG-001"] || []).map((r) => r.process_id || r.id).filter(Boolean), ...processes.map((p) => p.id)]) };
    const highlights = await PK.readHighlights(PACK.dir, pout, ctx); const news = await PK.readNews(PACK.dir, pout, ctx, JSZip);
    // the timeline (ONE Data Standard Part G): moments, each with its story file
    const tf = path.join(PACK.dir, "timeline", "moments.csv");
    const timeline = fs.existsSync(tf) ? csv(`${PACK.rel}timeline/moments.csv`).map((m) => ({ ...m, importance: +m.importance || 1, links: (m.links || "").split(";").map((x) => x.trim()).filter(Boolean),
      story: (m.story || "").replace(/^news\/|\.(md|docx)$/g, "") })) : [];
    // the guide (packs/<pack>/guide.md): what happens, where ONE picks it up, what to do; "Behind the scenario" is kept apart so the page can hide it
    const gf = path.join(PACK.dir, "guide.md"); let guide = null;
    if (fs.existsSync(gf)) { const fm = PK.frontMatter(fs.readFileSync(gf, "utf8")); const body = fm.body || ""; const k = body.search(/^##\s+Behind the scenario\s*$/m);
      guide = { title: (fm.fields || fm.f || {}).title || "", html: PK.mdToHtml(k >= 0 ? body.slice(0, k) : body, () => null), behind: k >= 0 ? PK.mdToHtml(body.slice(k).replace(/^##[^\n]*\n/, ""), () => null) : "" }; }
    const pd = { pack: { ...PACK.meta, id: PACK.id, path: PACK.rel }, registers: reg, guide,
      kpi: kpi ? { defs: kpi.defs, targets: kpi.targets, notes: kpi.monthly.filter((m) => m.note).map(({ month, site, kpi_id, note }) => ({ month, site, kpi_id, note })) } : null,
      highlights: highlights.items, news: news.items, timeline };
    // pictures sit beside the pack's data: point the page at them
    const json = JSON.stringify(pd).replace(/(["'(=])media\/(news|highlights)\//g, `$1packs/${PACK.id}/media/$2/`);
    fs.mkdirSync(pout, { recursive: true }); fs.writeFileSync(path.join(pout, "data.json"), json); sizes.push(`${PACK.id} ${(json.length / 1048576).toFixed(1)} MB`);
    // the pack as one zip file, so it can be downloaded, sent or loaded elsewhere (portal/dist/packs/<pack>.zip)
    const z = new JSZip(); const add = (dir, at) => { for (const f of fs.readdirSync(dir)) { const p = path.join(dir, f); if (fs.statSync(p).isDirectory()) add(p, `${at}${f}/`); else z.file(`${at}${f}`, fs.readFileSync(p)); } };
    add(PACK.dir, `${PACK.id}/`); fs.writeFileSync(path.join(OUT, "packs", `${PACK.id}.zip`), await z.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
    packList.push({ id: PACK.id, name: PACK.meta.name || PACK.id, description: PACK.meta.description || "", reference: PACK.id === "ace-default", period: PACK.meta.period || null,
      moments: timeline.length, stories: news.items.length, guide: !!guide });
    reports.push({ line: `— ${PACK.id} (${PACK.meta.name || "no name"})`, problems: [] }, kpi && kpi.report, highlights.report, news.report);
    if (!first) first = JSON.parse(json);
  }
  for (const id of PK.allPacks(ROOT)) await buildPack(id);
  const core = { built: new Date().toISOString(), protocol: { version: P.version, elements: P.elements, expectations: P.expectations, systems: P.systems, types: P.types,
    sites: P.sites, functions: P.functions, planned: P.document_register.planned }, docs, gate, people: ppl, company, processes,
    odnaTypes: JSON.parse(fs.readFileSync(path.join(ROOT, "standards/operating-model/odna-types.json"), "utf8")),
    diagramTheme: JSON.parse(fs.readFileSync(path.join(ROOT, "standards/illustrations/one-diagram-theme.json"), "utf8")),
    icons: fs.existsSync(path.join(ROOT, "standards/icons/one-icons.json")) ? JSON.parse(fs.readFileSync(path.join(ROOT, "standards/icons/one-icons.json"), "utf8")) : null,
    api: process.env.ONE_API || "https://oms-api.cynmark.app", packs: packList, defaultPack: packList[0].id };
  const data = { ...core, ...first };
  const out = OUT; fs.mkdirSync(out, { recursive: true });
  // the original Word files, so the owner's "Download for Word" can write tracked changes into the real document
  fs.mkdirSync(path.join(out, "docs"), { recursive: true });
  const brand = path.join(ROOT, "company/branding"); if (fs.existsSync(brand)) { fs.mkdirSync(path.join(out, "brand"), { recursive: true }); for (const f of fs.readdirSync(brand)) fs.copyFileSync(path.join(brand, f), path.join(out, "brand", f)); }
  for (const d of docs) fs.copyFileSync(path.join(ROOT, d.file), path.join(out, "docs", `${d.id}.docx`));
  const json = JSON.stringify(data);
  fs.writeFileSync(path.join(out, "one-data.json"), json);
  // inline into the page
  const src = path.join(ROOT, "portal/src");
  if (fs.existsSync(path.join(src, "index.html"))) {
    let html = fs.readFileSync(path.join(src, "index.html"), "utf8");
    const css = ["style.css", "process.css", "engage.css", "operating-model.css", "odna-illustrations.css", "odna-investigation.css", "odna-map.css"].filter((f) => fs.existsSync(path.join(src, f))).map((f) => fs.readFileSync(path.join(src, f), "utf8")).join("\n");
    // process.js (Process and Improvement dimensions) runs inside the same script as app.js, before the first route is drawn
    let js = fs.readFileSync(path.join(src, "app.js"), "utf8"); const pjs = path.join(src, "process.js");
    // engage.js (wheel panel, KPIs, news) follows process.js
    if (fs.existsSync(pjs) || fs.existsSync(path.join(src, "engage.js"))) { const extra = ["process.js", "engage.js", "operating-model.js", "odna-illustrations.js", "odna-investigation.js", "operating-model-ui.js", "odna-investigation-ui.js", "odna-map.js", "odna-map-ui.js"].filter((f) => fs.existsSync(path.join(src, f))).map((f) => fs.readFileSync(path.join(src, f), "utf8")).join("\n"); const at = js.lastIndexOf("\ngo();"); js = at >= 0 ? js.slice(0, at) + "\n" + extra + js.slice(at) : js + "\n" + extra; }
    // the shared data goes in the page; the app script runs once the chosen pack's data has arrived (portal/src/loader.js)
    fs.writeFileSync(path.join(out, "one.js"), js);
    fs.mkdirSync(path.join(out, "vendor"), { recursive: true });
    const browserZip = path.join(path.dirname(require.resolve("jszip")), "../dist/jszip.min.js");
    if (fs.existsSync(browserZip)) fs.copyFileSync(browserZip, path.join(out, "vendor", "jszip.min.js"));
    const loader = fs.readFileSync(path.join(src, "loader.js"), "utf8");
    const cj = JSON.stringify(core);
    html = html.replace("<!--STYLE-->", () => `<style>\n${css}\n</style>`).replace("<!--DATA-->", () => `<script>window.ONE_CORE=${cj.replace(/<\//g, "<\\/")};</script>`)
               .replace("<!--SCRIPT-->", () => `<script>\n${loader}\n</script>`);
    fs.writeFileSync(path.join(out, "index.html"), html);
  }
  const nb = docs.reduce((a, d) => a + d.sections.reduce((b, s) => b + s.blocks.filter((x) => ["req", "resp", "appr", "rec", "ctl"].includes(x.k)).length, 0), 0);
  console.log(`Data packs: ${packList.map((p) => p.id).join(", ")} (default ${packList[0].id}); data ${sizes.join(", ")}`);
  PK.printReport(reports);
  console.log(`Document pictures: ${PICS.found} found in ${PICS.docs.size} document(s), ${PICS.shown} shown, ${PICS.skipped} skipped (cover and front pages), ${PICS.unsupported} not web pictures (shown as "available in the Word document")`);
  console.log(`Photograph slots: ${(PICS.photos || 0) + (PICS.slots || 0)} in documents, ${PICS.photos || 0} filled from finals/images, ${PICS.slots || 0} still showing the placeholder`);
  console.log(`ONE portal data: ${docs.length} documents, ${docs.reduce((a, d) => a + d.sections.length, 0)} sections, ${nb} binding statements, ${ppl.length} people, shared data ${(JSON.stringify(core).length / 1048576).toFixed(1)} MB`);
})();
