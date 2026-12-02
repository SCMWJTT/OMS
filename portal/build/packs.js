/* ONE data packs: reads kpi/, highlights/ and news/ inside the active pack folder (packs/<pack>/) (ONE Data Standard v1.0),
 * checks every file, copies or shrinks pictures into portal/dist, and returns what the portal draws.
 * A file with a problem is left out and named in the report; the rest still builds. */
const fs = require("fs"), path = require("path");
let sharp = null; try { sharp = require("sharp"); } catch (e) { /* pictures are copied at full size when sharp is not installed */ }

const MAXW = 1600;
// the active pack: one.config.json at the top of the repository names it; messages name files from the repository root
let REL = "";
function activePack(ROOT, want) {
  let id = "ace-default";
  const cfg = path.join(ROOT, "one.config.json");
  if (fs.existsSync(cfg)) { const c = JSON.parse(fs.readFileSync(cfg, "utf8")); if (c.active_pack) id = c.active_pack; }
  if (want) id = want;
  const dir = path.join(ROOT, "packs", id);
  if (!fs.existsSync(dir)) throw new Error(`Data pack "${id}" named in one.config.json was not found in packs/`);
  const mf = path.join(dir, "pack.json");
  const meta = fs.existsSync(mf) ? JSON.parse(fs.readFileSync(mf, "utf8")) : { id };
  REL = `packs/${id}/`;
  return { id, dir, rel: REL, meta };
}
const WEB = new Set([".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"]);

/** Save a picture for the web. Shrinks large JPG/PNG when sharp is available. Returns { src, w, h } or { unsupported: true }. */
async function savePicture(buf, ext, outDir, base, relDir) {
  ext = ext.toLowerCase(); if (ext === ".jpeg") ext = ".jpg";
  if (!WEB.has(ext)) return { unsupported: true, ext };
  fs.mkdirSync(outDir, { recursive: true });
  let w = 0, h = 0, data = buf;
  if (sharp && ext !== ".svg" && ext !== ".gif") {
    try {
      const img = sharp(buf, { failOn: "none" }); const meta = await img.metadata(); w = meta.width || 0; h = meta.height || 0;
      if (w > MAXW) { h = Math.round(h * MAXW / w); w = MAXW; }
      const pipe = sharp(buf, { failOn: "none" }).resize({ width: Math.min(meta.width || MAXW, MAXW), withoutEnlargement: true });
      data = ext === ".png" ? await pipe.png({ compressionLevel: 9 }).toBuffer()
        : ext === ".webp" ? await pipe.webp({ quality: 82 }).toBuffer() : await pipe.jpeg({ quality: 82, mozjpeg: true }).toBuffer();
      if (data.length > buf.length && (meta.width || 0) <= MAXW) data = buf; // never make a small picture bigger
      if (ext === ".png" && data.length > 400000 && (!meta.hasAlpha || (await sharp(data).stats()).isOpaque)) { data = await sharp(data).jpeg({ quality: 82, mozjpeg: true }).toBuffer(); ext = ".jpg"; } // a photo saved as PNG
    } catch (e) { data = buf; }
  }
  const name = base + ext; fs.writeFileSync(path.join(outDir, name), data);
  return { src: `${relDir}/${name}`, w, h };
}

// ---------- small readers ----------
function frontMatter(text) {
  const m = text.match(/^﻿?---\s*\r?\n([\s\S]*?)\r?\n---\s*\r?\n?([\s\S]*)$/); if (!m) return null;
  const f = {};
  for (const line of m[1].split(/\r?\n/)) {
    const kv = line.match(/^([A-Za-z_]+)\s*:\s*(.*)$/); if (!kv) continue;
    let v = kv[2].trim();
    if (/^\[.*\]$/.test(v)) v = v.slice(1, -1).split(",").map((s) => s.trim().replace(/^["']|["']$/g, "")).filter(Boolean);
    else v = v.replace(/^["']|["']$/g, "");
    f[kv[1].toLowerCase()] = v;
  }
  return { f, body: m[2].trim() };
}
const escH = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const inline = (s) => escH(s).replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>").replace(/(^|[^*])\*([^*]+)\*/g, "$1<em>$2</em>")
  .replace(/\[([^\]]+)\]\((https?:[^)\s]+|#\/[^)\s]+)\)/g, '<a href="$2">$1</a>');
/** A small Markdown reader: paragraphs, lists, quotes, headings, bold, italic, links, pictures (by name). */
function mdToHtml(md, pic) {
  const out = [];
  for (const blk of md.split(/\r?\n\s*\r?\n/)) {
    const b = blk.trim(); if (!b) continue;
    const img = b.match(/^!\[([^\]]*)\]\(([^)]+)\)$/);
    if (img) { const p = pic(img[2]); out.push(p ? `<figure><img loading="lazy" src="${p.src}" alt="${escH(img[1])}">${img[1] ? `<figcaption>${escH(img[1])}</figcaption>` : ""}</figure>` : ""); continue; }
    if (/^#{1,4}\s/.test(b)) { out.push(`<h3>${inline(b.replace(/^#+\s*/, ""))}</h3>`); continue; }
    if (/^>/.test(b)) { const t = b.split(/\r?\n/).map((l) => l.replace(/^>\s?/, "")).join(" "); const [q, by] = t.split(/\s+[—–-]{1,2}\s+(?=[^—–-]+$)/); out.push(`<blockquote><p>${inline(q)}</p>${by ? `<cite>${inline(by)}</cite>` : ""}</blockquote>`); continue; }
    if (/^([-*]|\d+\.)\s/.test(b)) { const ol = /^\d+\./.test(b); out.push(`<${ol ? "ol" : "ul"}>${b.split(/\r?\n/).map((l) => `<li>${inline(l.replace(/^([-*]|\d+\.)\s+/, ""))}</li>`).join("")}</${ol ? "ol" : "ul"}>`); continue; }
    out.push(`<p>${inline(b.replace(/\r?\n/g, " "))}</p>`);
  }
  return out.join("\n");
}
function parseCsv(text) {
  const rows = []; let row = [], f = "", q = false; text = text.replace(/^﻿/, "");
  for (let i = 0; i < text.length; i++) { const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
    else if (c === '"') q = true; else if (c === ",") { row.push(f); f = ""; } else if (c === "\n" || c === "\r") { if (c === "\r" && text[i + 1] === "\n") i++; row.push(f); rows.push(row); row = []; f = ""; } else f += c; }
  if (f || row.length) { row.push(f); rows.push(row); }
  const head = (rows.shift() || []).map((h) => h.trim());
  return { head, rows: rows.filter((r) => r.some((x) => x.trim() !== "")).map((r) => Object.fromEntries(head.map((h, i) => [h, (r[i] ?? "").trim()]))) };
}
const ISO = /^\d{4}-\d{2}-\d{2}$/, MONTH = /^\d{4}-\d{2}$/;

// ---------- Part A: KPIs ----------
function readKpis(ROOT, ctx) {
  const dir = path.join(ROOT, "kpi"); const rep = { problems: [] };
  if (!fs.existsSync(path.join(dir, "kpis.csv"))) return null;
  const defs = parseCsv(fs.readFileSync(path.join(dir, "kpis.csv"), "utf8")).rows;
  const ids = new Set(); const okDefs = [];
  for (const d of defs) {
    if (!/^[A-Z0-9][A-Z0-9-]*$/.test(d.kpi_id)) { rep.problems.push(`${REL}kpi/kpis.csv: KPI ID "${d.kpi_id}" must be capitals, digits and hyphens`); continue; }
    if (ids.has(d.kpi_id)) { rep.problems.push(`${REL}kpi/kpis.csv: ${d.kpi_id} is listed twice; the second row is ignored`); continue; }
    if (d.oms_tag && !ctx.tags.has(d.oms_tag)) rep.problems.push(`${REL}kpi/kpis.csv: ${d.kpi_id} has OMS tag ${d.oms_tag}, which is not one of the 54 expectations`);
    if (!d.element && d.oms_tag) d.element = d.oms_tag.split(".")[0];
    ids.add(d.kpi_id); okDefs.push(d);
  }
  const targets = fs.existsSync(path.join(dir, "targets.csv")) ? parseCsv(fs.readFileSync(path.join(dir, "targets.csv"), "utf8")).rows.filter((t) => {
    if (!ids.has(t.kpi_id)) { rep.problems.push(`${REL}kpi/targets.csv: target for unknown KPI ${t.kpi_id}`); return false; }
    if (t.value && isNaN(+t.value)) { rep.problems.push(`${REL}kpi/targets.csv: ${t.kpi_id} ${t.year} value "${t.value}" is not a number`); return false; }
    return true; }) : [];
  const monthly = []; let files = 0, rows = 0;
  const hdir = path.join(dir, "history");
  for (const f of fs.existsSync(hdir) ? fs.readdirSync(hdir).sort() : []) {
    if (!f.endsWith(".csv")) continue; const id = f.slice(0, -4);
    if (!ids.has(id)) { rep.problems.push(`${REL}kpi/history/${f}: no KPI ${id} in kpis.csv; file skipped`); continue; }
    const seen = new Map(); let bad = 0;
    for (const r of parseCsv(fs.readFileSync(path.join(hdir, f), "utf8")).rows) {
      if (!MONTH.test(r.month) || !ctx.sites.has(r.site) || r.value === "" || isNaN(+r.value)) { bad++; continue; }
      seen.set(`${r.month}|${r.site}`, { month: r.month, site: r.site, kpi_id: id, value: r.value, note: r.note || "" }); // a later row for the same month replaces the earlier one
    }
    if (bad) rep.problems.push(`${REL}kpi/history/${f}: ${bad} row(s) skipped (month must be YYYY-MM, site a known code, value a number)`);
    for (const v of seen.values()) monthly.push(v); files++; rows += seen.size;
  }
  for (const d of okDefs) if (!monthly.some((m) => m.kpi_id === d.kpi_id)) rep.problems.push(`${REL}kpi: ${d.kpi_id} has no history file yet`);
  monthly.sort((a, b) => a.month.localeCompare(b.month) || a.site.localeCompare(b.site));
  rep.line = `Data packs: ${okDefs.length} KPIs, ${files} history files, ${rows.toLocaleString("en-GB")} rows, ${targets.length} targets`;
  return { defs: okDefs, targets, monthly, report: rep };
}

/** The portal's existing pages read PRF-REG-001_kpis and PRF-REG-001_monthly: build them from the data pack so nothing else changes. */
function kpiRegisters(k) {
  const yr = (t) => +t.year;
  const kpis = k.defs.map((d) => { const t = k.targets.filter((x) => x.kpi_id === d.kpi_id && x.site === "ACE").sort((a, b) => yr(b) - yr(a))[0];
    return { kpi_id: d.kpi_id, name: d.name, unit: d.unit, category: d.category, family: d.family, oms_tag: d.oms_tag, owner: d.owner, target: t ? t.target : "", better: d.better, scope: d.scope }; });
  return { "PRF-REG-001_kpis": kpis, "PRF-REG-001_monthly": k.monthly.map(({ month, site, kpi_id, value }) => ({ month, site, kpi_id, value })) };
}

// ---------- links shared by news and highlights ----------
function checkLinks(list, where, ctx, rep) {
  const ok = [];
  for (const l of list || []) {
    const m = String(l).match(/^(KPI|DOC|PRS|EV|CI|RISK|PERSON):(.+)$/); if (!m) { rep.problems.push(`${where}: link "${l}" should look like KPI:SCE-DONE or DOC:ACE-AIM-STD-001`); continue; }
    const [, kind, id] = m; const known = ctx.known[kind];
    if (known && !known.has(id)) rep.problems.push(`${where}: ${kind} ${id} not found (link kept, shown as plain text)`);
    ok.push({ kind, id });
  }
  return ok;
}
function commonChecks(f, where, ctx, rep) {
  const errs = [];
  if (!f.title) errs.push("title is missing");
  if (!ISO.test(f.date || "")) errs.push("date must be written YYYY-MM-DD");
  if (!["1", "2", "3"].includes(String(f.importance))) errs.push("importance must be 1, 2 or 3");
  if (f.element && !(+f.element >= 1 && +f.element <= 10)) errs.push("element must be 1 to 10");
  if (f.site && !ctx.sites.has(f.site)) errs.push(`site ${f.site} is not a known site code`);
  if (f.expires && !ISO.test(f.expires)) errs.push("expires must be written YYYY-MM-DD");
  if (errs.length) { rep.problems.push(`${where}: ${errs.join("; ")}`); return false; }
  return true;
}

// ---------- Part B: highlights ----------
async function readHighlights(ROOT, out, ctx) {
  const dir = path.join(ROOT, "highlights"), rep = { problems: [] }, items = [];
  if (!fs.existsSync(dir)) return { items, report: { line: "Highlights: none", problems: [] } };
  for (const file of fs.readdirSync(dir).sort()) {
    if (!file.endsWith(".md") || /^README/i.test(file)) continue; const where = `${REL}highlights/${file}`;
    const fm = frontMatter(fs.readFileSync(path.join(dir, file), "utf8")); if (!fm) { rep.problems.push(`${where}: no header block between --- lines`); continue; }
    const f = fm.f; if (!f.element) { rep.problems.push(`${where}: element is required`); continue; }
    if (!commonChecks(f, where, ctx, rep)) continue;
    if (f.kpi && !ctx.known.KPI.has(f.kpi)) rep.problems.push(`${where}: KPI ${f.kpi} not found`);
    let pic = null;
    if (f.image) { const p = path.join(dir, "images", f.image); if (fs.existsSync(p)) pic = await savePicture(fs.readFileSync(p), path.extname(p), path.join(out, "media/highlights"), path.basename(f.image, path.extname(f.image)), "media/highlights"); else rep.problems.push(`${where}: picture ${f.image} not found in ${REL}highlights/images`); }
    const links = []; for (const k of ["process", "doc", "ci", "event"]) if (f[k]) links.push({ kind: { process: "PRS", doc: "DOC", ci: "CI", event: "EV" }[k], id: f[k] });
    items.push({ id: file.slice(0, -3), title: f.title, date: f.date, element: +f.element, importance: +f.importance, kpi: f.kpi || "", before: f.before ?? "", after: f.after ?? "",
      site: f.site || "", links, image: pic && !pic.unsupported ? pic : null, html: mdToHtml(fm.body, () => null) });
  }
  items.sort((a, b) => b.date.localeCompare(a.date));
  rep.line = `Highlights: ${items.length} files read`; return { items, report: rep };
}

// ---------- Part D: news ----------
async function readNewsDocx(file, JSZip, out, id) {
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const xml = await zip.file("word/document.xml").async("string");
  const rels = {}; const rx = (await zip.file("word/_rels/document.xml.rels")?.async("string")) || "";
  for (const m of rx.matchAll(/<Relationship\b[^>]*>/g)) { const a = m[0]; const i = (a.match(/Id="([^"]+)"/) || [])[1], t = (a.match(/Target="([^"]+)"/) || [])[1]; if (i && t) rels[i] = t; }
  const dec = (s) => s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, "&");
  const runs = (p) => [...p.matchAll(/<w:r[\s>][\s\S]*?<\/w:r>/g)].map((r) => { const t = dec(((r[0].match(/<w:t(?:\s[^>]*)?>[^<]*<\/w:t>/g)) || []).map((x) => x.replace(/<[^>]+>/g, "")).join(""));
    if (!t) return ""; const b = /<w:b(?:\s+w:val="(?:1|true)")?\s*\/>/.test(r[0]), it = /<w:i(?:\s+w:val="(?:1|true)")?\s*\/>/.test(r[0]); let h = escH(t); if (b) h = `<strong>${h}</strong>`; if (it) h = `<em>${h}</em>`; return h; }).join("");
  const plain = (p) => dec(((p.match(/<w:t(?:\s[^>]*)?>[^<]*<\/w:t>/g)) || []).map((x) => x.replace(/<[^>]+>/g, "")).join("")).replace(/\s+/g, " ").trim();
  const f = {}; const html = []; const pics = []; let n = 0, lastFig = null;
  // the story card: the first table, two columns (label | value)
  const tbl = xml.match(/<w:tbl>[\s\S]*?<\/w:tbl>/);
  if (tbl) for (const r of tbl[0].matchAll(/<w:tr[\s>][\s\S]*?<\/w:tr>/g)) { const c = [...r[0].matchAll(/<w:tc>[\s\S]*?<\/w:tc>/g)].map((x) => plain(x[0])); if (c.length >= 2) { const k = c[0].toLowerCase().replace(/[^a-z]/g, ""); let v = c[1].trim(); if (k === "keywords" || k === "links") v = v.split(/[,;]/).map((s) => s.trim()).filter(Boolean); if (v.length) f[k] = v; } }
  const body = tbl ? xml.replace(tbl[0], "") : xml;
  for (const pm of body.matchAll(/<w:p(?=[\s>])[^>]*>[\s\S]*?<\/w:p>/g)) {
    const p = pm[0], st = (p.match(/<w:pStyle w:val="([^"]+)"/) || [])[1] || "Normal", t = plain(p);
    for (const rid of [...p.matchAll(/<a:blip\b[^>]*r:embed="([^"]+)"/g), ...p.matchAll(/<v:imagedata\b[^>]*r:id="([^"]+)"/g)].map((x) => x[1])) {
      const tgt = rels[rid]; if (!tgt) continue; const zf = zip.file("word/" + tgt.replace(/^\.?\//, "")); if (!zf) continue;
      const alt = (p.match(/<wp:docPr\b[^>]*descr="([^"]*)"/) || [])[1] || "";
      const pic = await savePicture(Buffer.from(await zf.async("uint8array")), path.extname(tgt), path.join(out, "media/news"), `${id}-${++n}`, "media/news");
      if (pic.unsupported) continue; pics.push(pic); lastFig = html.length; html.push({ fig: pic, alt: dec(alt), cap: "" });
    }
    if (!t) continue;
    if (/^(NewsHeadline|Headline|Title)$/.test(st)) { f.title = t; continue; }
    if (/^(NewsStandfirst|Standfirst|Subtitle)$/.test(st)) { f.standfirst = t; continue; }
    if (/^(Caption|NewsCaption)$/.test(st)) { if (lastFig != null && !html[lastFig].cap) html[lastFig].cap = t; else html.push(`<p class="cap">${escH(t)}</p>`); continue; }
    if (/^(NewsQuote|Quote|IntenseQuote)$/.test(st)) { const [q, by] = t.split(/\s+[—–]\s+(?=[^—–]+$)/); html.push(`<blockquote><p>${escH(q)}</p>${by ? `<cite>${escH(by)}</cite>` : ""}</blockquote>`); continue; }
    if (/^(NewsInstruction|NewsKicker)$/.test(st)) continue; // guidance text and the label in the template
    if (/^Heading/.test(st)) { html.push(`<h3>${escH(t)}</h3>`); continue; }
    if (/List/.test(st)) { html.push(`<ul><li>${runs(p)}</li></ul>`); continue; }
    html.push(`<p>${runs(p)}</p>`);
  }
  const first = html.find((h) => typeof h === "object");
  const bodyHtml = html.map((h) => typeof h === "string" ? h : h === first ? "" : `<figure><img loading="lazy" src="${h.fig.src}" alt="${escH(h.alt || h.cap)}">${h.cap ? `<figcaption>${escH(h.cap)}</figcaption>` : ""}</figure>`).join("\n").replace(/<\/ul>\n<ul>/g, "");
  if (first) { f._pic = first.fig; f.caption = f.caption || first.cap; }
  return { f, html: bodyHtml, pics: pics.length };
}

async function readNews(ROOT, out, ctx, JSZip) {
  const dir = path.join(ROOT, "news"), rep = { problems: [] }, items = []; let md = 0, wd = 0, npics = 0;
  if (!fs.existsSync(dir)) return { items, report: { line: "News: none", problems: [] } };
  for (const file of fs.readdirSync(dir).sort()) {
    const where = `${REL}news/${file}`, id = file.replace(/\.(md|docx)$/i, "");
    if (/^README/i.test(file) || file.startsWith("~$")) continue;
    let f, html, pic = null;
    if (/\.md$/i.test(file)) {
      const fm = frontMatter(fs.readFileSync(path.join(dir, file), "utf8")); if (!fm) { rep.problems.push(`${where}: no header block between --- lines`); continue; }
      f = fm.f; if (!commonChecks(f, where, ctx, rep)) continue;
      const getPic = (name) => { const p = path.join(dir, "images", name); return fs.existsSync(p) ? p : null; };
      const pend = []; html = mdToHtml(fm.body, (name) => { const p = getPic(name); if (!p) { rep.problems.push(`${where}: picture ${name} not found in ${REL}news/images`); return null; } const ext = path.extname(p); pend.push([p, ext, path.basename(name, ext)]); return { src: `media/news/${path.basename(name, ext)}${ext.toLowerCase() === ".jpeg" ? ".jpg" : ext.toLowerCase()}` }; });
      for (const [p, ext, base] of pend) { await savePicture(fs.readFileSync(p), ext, path.join(out, "media/news"), base, "media/news"); npics++; }
      if (f.image) { const p = getPic(f.image); if (p) { pic = await savePicture(fs.readFileSync(p), path.extname(p), path.join(out, "media/news"), path.basename(f.image, path.extname(f.image)), "media/news"); npics++; } else rep.problems.push(`${where}: picture ${f.image} not found in ${REL}news/images`); }
      md++;
    } else if (/\.docx$/i.test(file)) {
      if (!JSZip) { rep.problems.push(`${where}: Word reader not installed`); continue; }
      let r; try { r = await readNewsDocx(path.join(dir, file), JSZip, out, id); } catch (e) { rep.problems.push(`${where}: could not be read as a Word file (${e.message})`); continue; }
      f = r.f; html = r.html; pic = f._pic || null; npics += r.pics;
      if (!commonChecks(f, where, ctx, rep)) continue; wd++;
    } else continue;
    items.push({ id, title: f.title, standfirst: f.standfirst || "", date: f.date, importance: +f.importance, keywords: [].concat(f.keywords || []), site: f.site || "",
      element: f.element ? +f.element : 0, links: checkLinks([].concat(f.links || []), where, ctx, rep), image: pic && !pic.unsupported ? pic : null, caption: f.caption || "",
      author: f.author || "", expires: f.expires || "", format: /\.docx$/i.test(file) ? "word" : "markdown", html });
  }
  items.sort((a, b) => b.date.localeCompare(a.date) || a.importance - b.importance);
  rep.line = `News: ${items.length} stories read (${md} Markdown, ${wd} Word), ${npics} pictures`; return { items, report: rep };
}

function printReport(reps) {
  for (const r of reps) { if (!r) continue; console.log(`${r.line}: ${r.problems.length ? `${r.problems.length} problem(s)` : "OK"}`); for (const p of r.problems) console.log(`  - ${p}`); }
}

/** Every pack in packs/ (a folder with a pack.json), the default named in one.config.json first. */
function allPacks(ROOT) {
  const def = activePack(ROOT).id;
  const ids = fs.readdirSync(path.join(ROOT, "packs")).filter((d) => fs.existsSync(path.join(ROOT, "packs", d, "pack.json")));
  return [def, ...ids.filter((d) => d !== def && d !== "ace-default").sort(), ...(def !== "ace-default" && ids.includes("ace-default") ? ["ace-default"] : [])];
}
module.exports = { activePack, allPacks, savePicture, readKpis, kpiRegisters, readHighlights, readNews, printReport, parseCsv, frontMatter, mdToHtml };
