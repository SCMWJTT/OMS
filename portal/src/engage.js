// ================================================================ ENGAGEMENT: wheel panel, KPIs, news (ONE Data Standard v1.0)
// Everything here is drawn from kpi/, highlights/ and news/ in the active data pack (packs/<pack>/). Change a file, push, and these pages change.

const KDEF = Object.fromEntries((D.kpi?.defs || []).map((d) => [d.kpi_id, d]));
const KTGT = D.kpi?.targets || [];
const KNOTE = D.kpi?.notes || [];
const MONTHLY = REG["PRF-REG-001_monthly"] || [];
const NEWS = (D.news || []).filter((n) => toDate(n.date) <= TODAY && (!n.expires || toDate(n.expires) >= TODAY));
const NEWSBY = Object.fromEntries((D.news || []).map((n) => [n.id, n]));
const HL = D.highlights || [];
const STC = { good: "#2E8B57", warn: "#D99A1E", bad: "#C8402F", none: "#A8B5BB" };
const STW = { good: "On target", warn: "Close to target", bad: "Off target", none: "No target set" };

// ---------- KPI helpers ----------
const kSeries = (id, site = "ACE") => site === "ACE" && SERIES[id] ? SERIES[id] : MONTHLY.filter((r) => r.kpi_id === id && r.site === site).map((r) => [r.month, +r.value]);
const kSites = (id) => [...new Set(MONTHLY.filter((r) => r.kpi_id === id).map((r) => r.site))];
const kTarget = (id, year, site = "ACE") => KTGT.find((t) => t.kpi_id === id && t.site === site && t.year === String(year));
const kFmt = (id, v) => { if (v === "" || v == null || isNaN(v)) return "–"; const d = +(KDEF[id]?.decimals ?? 1); const x = +v; return Math.abs(x) >= 1000 ? Math.round(x).toLocaleString() : x.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: d }); };
const kUnit = (id) => { const u = KDEF[id]?.unit || ""; return u === "count" ? "" : u === "rate" ? "" : u; };
const monthName = (m) => { const [y, mm] = m.split("-"); return `${MON[+mm - 1]} ${y}`; };
function kStatus(id, site = "ACE") {
  const s = kSeries(id, site); if (!s.length) return { st: "none" };
  const [month, v] = s[s.length - 1]; const t = kTarget(id, month.slice(0, 4), site) || (site !== "ACE" ? kTarget(id, month.slice(0, 4)) : null);
  if (!t || !t.operator || t.value === "") return { st: "none", v, month, t };
  const x = +t.value, op = t.operator;
  const meets = op === "≥" ? v >= x : op === ">" ? v > x : op === "≤" ? v <= x : op === "<" ? v < x : v === x;
  if (meets) return { st: "good", v, month, t };
  const up = (KDEF[id]?.better || (op === "≥" || op === ">" ? "up" : "down")) === "up";
  let warn;
  if (t.amber_at !== "" && t.amber_at != null) warn = up ? v >= +t.amber_at : v <= +t.amber_at;
  else warn = x !== 0 && Math.abs(v - x) <= Math.abs(x) * 0.05;
  return { st: warn ? "warn" : "bad", v, month, t };
}
function kConfidence(id) {
  const s = kSeries(id); if (!s.length) return ["Low", "No data yet"];
  const last = s[s.length - 1][0]; const end = new Date(+last.slice(0, 4), +last.slice(5, 7), 0); const age = Math.round((TODAY - end) / 864e5);
  const months = new Set(s.map((p) => p[0])); let gaps = 0; for (let i = 1; i <= 12; i++) { const d = new Date(end.getFullYear(), end.getMonth() - i + 1, 1); const k = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`; if (!months.has(k)) gaps++; }
  const hand = /\b(log|cards|schedule|by hand|entered)\b/i.test(KDEF[id]?.source || "");
  if (age <= 45 && !gaps && !hand) return ["High", `From a named system; latest month is ${age} days old; no gaps in 12 months`];
  if (age <= 75 && gaps <= 1) return ["Medium", hand ? "Kept by hand or in a simple log" : gaps ? "One month missing in the last 12" : `Latest month is ${age} days old`];
  return ["Low", `${gaps} month(s) missing in the last 12; latest month is ${age} days old`];
}
const stDot = (st, size = 10) => `<span class="stdot" style="--s:${size}px;background:${STC[st]}" data-tip="${STW[st]}"></span>`;

// a small chart: last N months, target as a dashed line
function miniChart(id, n = 13, col = "#0B5563", W = 220, H = 54) {
  const s = kSeries(id).slice(-n); if (s.length < 2) return "";
  const v = s.map((p) => p[1]); const t = kStatus(id).t; const tv = t && t.value !== "" ? +t.value : null;
  const all = tv == null ? v : [...v, tv]; let lo = Math.min(...all), hi = Math.max(...all); if (hi === lo) { hi += 1; lo -= 1; }
  const sx = (i) => 3 + (i / (v.length - 1)) * (W - 8), sy = (x) => H - 5 - ((x - lo) / (hi - lo)) * (H - 12);
  const path = v.map((x, i) => `${i ? "L" : "M"}${sx(i).toFixed(1)},${sy(x).toFixed(1)}`).join(" ");
  const area = `${path} L${sx(v.length - 1).toFixed(1)},${H} L${sx(0).toFixed(1)},${H} Z`;
  return `<svg class="mini" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true"><path d="${area}" fill="${col}" opacity=".10"/>${tv != null ? `<line x1="0" x2="${W}" y1="${sy(tv).toFixed(1)}" y2="${sy(tv).toFixed(1)}" stroke="#7D8D95" stroke-width="1.2" stroke-dasharray="4 3"/>` : ""}<path d="${path}" fill="none" stroke="${col}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/><circle cx="${sx(v.length - 1)}" cy="${sy(v[v.length - 1])}" r="3.6" fill="${col}"/></svg>`;
}
function pulseCard(id) {
  const d = KDEF[id]; if (!d) return ""; const k = kStatus(id); const n = +d.element || 0; const col = n ? ECOL[n] : "#5B6B73";
  const s = kSeries(id); const prev = s.length > 12 ? s[s.length - 13][1] : null; const chg = prev != null && k.v != null ? k.v - prev : null;
  const good = chg == null || chg === 0 ? null : (d.better === "up") === chg > 0;
  return `<a class="pcard" href="#/kpi/${id}" style="--c:${col}">
    <div class="ph"><span>${esc(d.name)}</span>${stDot(k.st)}</div>
    <div class="pv"><b>${kFmt(id, k.v)}</b><small>${esc(kUnit(id))}</small>${chg != null && chg !== 0 ? `<em class="${good ? "up" : "dn"}" data-tip="Change against the same month last year">${chg > 0 ? "▲" : "▼"} ${kFmt(id, Math.abs(chg))}</em>` : ""}</div>
    ${miniChart(id, 13, col)}
    <div class="pf"><span>${k.month ? monthName(k.month) : ""}</span><span>${k.t ? `Target ${esc(k.t.target)}` : "No target"}</span></div></a>`;
}

// ---------- the wheel panel on the home page ----------
function watchItems(n) {
  const f = ELF[n]; const out = [];
  const gaps = EXP.filter((x) => x.element === n && COV.get(x.id).n === 0);
  out.push({ key: "gaps", icon: "mo.requirement", n: gaps.length, label: gaps.length === 1 ? "expectation not yet written" : "expectations not yet written", href: "#/gaps", items: gaps.slice(0, 3).map((x) => `<a href="#/exp/${x.id}">${x.id} ${esc(x.title)}</a>`) });
  const od = f.actions.filter((a) => !a.closed && toDate(a.due) < TODAY).sort((a, b) => a.due.localeCompare(b.due));
  out.push({ key: "act", icon: "mo.action", n: od.length, label: od.length === 1 ? "overdue action" : "overdue actions", href: `#/el/${n}`, items: od.slice(0, 3).map((a) => `${esc(a.title)} <span class="muted">due ${fmt(toDate(a.due))}</span>`) });
  const weak = f.ctls.filter((c) => c.status === "Active" && c.health !== "Effective").sort((a, b) => (a.health === "Degraded" ? -1 : 1));
  out.push({ key: "ctl", icon: "mo.control", n: weak.length, label: weak.length === 1 ? "control degraded or not tested" : "controls degraded or not tested", href: "#/controls", items: weak.slice(0, 3).map((c) => `${ctlChip(c.control_id)} ${esc(c.health)}`) });
  const red = Object.values(KDEF).filter((d) => +d.element === n && kStatus(d.kpi_id).st === "bad");
  out.push({ key: "kpi", icon: "data.kpi", n: red.length, label: red.length === 1 ? "KPI off target" : "KPIs off target", href: "#/kpis", items: red.slice(0, 3).map((d) => `<a href="#/kpi/${d.kpi_id}">${esc(d.name)}</a> <span class="muted">${kFmt(d.kpi_id, kStatus(d.kpi_id).v)} vs ${esc(kStatus(d.kpi_id).t.target)}</span>`) });
  const hi = f.risks.filter((r) => /High/.test(r.current_rating));
  out.push({ key: "risk", icon: "mo.risk", n: hi.length, label: hi.length === 1 ? "risk rated High or above" : "risks rated High or above", href: "#/risk", items: hi.slice(0, 3).map((r) => `<a href="#/risk/${r.risk_id}">${r.risk_id}</a> ${esc(r.title || r.risk || "")}`) });
  return out;
}
function winCard(h) {
  const n = h.element; const col = ECOL[n] || "#5B6B73"; const unit = h.kpi ? kUnit(h.kpi) : (h.before !== "" ? "%" : "");
  const fig = h.before !== "" && h.after !== "" ? `<div class="wfig"><span>${esc(h.before)}</span><i>→</i><b>${esc(h.after)}</b><small>${esc(unit)}</small></div>` : "";
  const pic = h.image ? `<img src="${esc(h.image.src)}" alt="" loading="lazy">` : `<span class="wico">${ico(`oms.element.${n}`, 46, { tip: false, badge: false })}</span>`;
  const href = h.kpi ? `#/kpi/${h.kpi}` : h.links[0] ? linkHref(h.links[0]) : "";
  return `<${href ? `a href="${href}"` : "div"} class="wcard" style="--c:${col}"><div class="wpic">${pic}</div><div class="wtx"><time>${fmt(toDate(h.date))}</time><h3>${esc(h.title)}</h3>${fig}<div class="small muted">${h.html.replace(/<\/?p>/g, " ")}</div></div></${href ? "a" : "div"}>`;
}
function elPanel(n) {
  const e = EL[n]; const col = ECOL[n]; const [cv, tot] = elCovered(n);
  const kp = Object.values(KDEF).filter((d) => +d.element === n && d.headline);
  const wins = HL.filter((h) => h.element === n);
  const watch = watchItems(n); const wTot = watch.reduce((a, w) => a + w.n, 0);
  const news = NEWS.filter((s) => s.element === n);
  const tabs = [["pulse", "Pulse", kp.length], ["wins", "Wins", wins.length], ["watch", "Watch", wTot], ...(news.length ? [["news", "News", news.length]] : [])];
  const body = {
    pulse: kp.length ? `<div class="pgrid">${kp.map((d) => pulseCard(d.kpi_id)).join("")}</div><p class="small muted pnote">Each card is one KPI file in <code>${PACKP}kpi/history/</code>. Dashed line: this year's target. Click a card for the full history.</p>` : `<p class="muted">No headline KPIs set for this element yet. Mark 2 to 4 KPIs with <code>headline = yes</code> in <code>${PACKP}kpi/kpis.csv</code>.</p>`,
    wins: wins.length ? `<div class="wlist">${wins.map(winCard).join("")}</div>` : `<p class="muted">No highlights yet for this element. Add one as a file in <code>${PACKP}highlights/</code>.</p>`,
    watch: `<div class="wgrid">${watch.map((w) => `<div class="wtile${w.n ? "" : " ok"}"><a class="wt" href="${w.href}">${ico(w.icon, 30, { tip: false, colour: w.n ? STC.bad : STC.good })}<b>${w.n || "✓"}</b></a><div class="wl">${w.n ? esc(w.label) : "None: " + esc(w.label)}</div>${w.items.length ? `<ul>${w.items.map((x) => `<li>${x}</li>`).join("")}</ul>` : ""}</div>`).join("")}</div>`,
    news: `<div class="nmini">${news.slice(0, 4).map((s) => newsCard(s, "row")).join("")}</div>`,
  };
  return `<div class="elpanel" style="--c:${col}" role="dialog" aria-label="Element ${n}: ${esc(e.title)}">
    <div class="eph">${ico(`oms.element.${n}`, 44, { tip: false })}<div><div class="epk">Element ${n} · ${GROUP(n)}</div><h2>${esc(e.title)}</h2></div>
      <div class="epring" data-tip="${cv} of ${tot} expectations written into issued documents"><svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="15" fill="none" stroke="#E3E9EB" stroke-width="5"/><circle cx="18" cy="18" r="15" fill="none" stroke="${col}" stroke-width="5" stroke-dasharray="${(94.25 * cv / tot).toFixed(1)} 94.25" transform="rotate(-90 18 18)"/></svg><span>${cv}/${tot}</span></div>
      <button class="epx" type="button" aria-label="Close" data-close>×</button></div>
    <p class="epd">${esc(firstSentence(elIntro(n).desc || ""))}</p>
    <div class="eptabs" role="tablist">${tabs.map(([k, l, c], i) => `<button role="tab" type="button" data-tab="${k}" aria-selected="${i === 0}">${l}<span>${c}</span></button>`).join("")}</div>
    ${tabs.map(([k], i) => `<div class="eppane" data-pane="${k}"${i ? " hidden" : ""}>${body[k]}</div>`).join("")}
    <div class="epf"><a class="btn" href="#/el/${n}">Go deeper: element ${n} →</a><span class="small muted">${n > 1 ? `<a href="#/wheel/${n - 1}" data-wheel="${n - 1}">← ${SHORT[n - 1]}</a>` : ""}${n < 10 ? ` · <a href="#/wheel/${n + 1}" data-wheel="${n + 1}">${SHORT[n + 1]} →</a>` : ""}</span></div></div>`;
}
function wireWheel(svg, side, intro) {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches; const hero = svg.closest(".hero"); let cur = 0;
  const pop = (n) => { for (const p of svg.querySelectorAll(".seg")) { p.classList.remove("in"); const k = +p.dataset.el; const [a0, a1] = segA(k), am = (a0 + a1) / 2;
    p.style.opacity = n && k !== n ? 0.28 : 1; p.style.transform = n && k === n ? `translate(${18 * Math.cos(am)}px,${18 * Math.sin(am)}px)` : ""; } };
  const open = (n, push = true) => {
    cur = n; hero.classList.add("open"); pop(n);
    side.innerHTML = elPanel(n); const pnl = side.firstElementChild; if (!reduce) { pnl.classList.add("enter"); requestAnimationFrame(() => requestAnimationFrame(() => pnl.classList.remove("enter"))); }
    $("#hubT").textContent = `${n}. ${SHORT[n]}`;
    if (push) history.replaceState(null, "", `#/wheel/${n}`);
    side.querySelectorAll("[data-tab]").forEach((b) => (b.onclick = () => { side.querySelectorAll("[data-tab]").forEach((x) => x.setAttribute("aria-selected", x === b)); side.querySelectorAll("[data-pane]").forEach((p) => (p.hidden = p.dataset.pane !== b.dataset.tab)); }));
    side.querySelector("[data-close]").onclick = close;
    side.querySelectorAll("[data-wheel]").forEach((a) => (a.onclick = (ev) => { ev.preventDefault(); open(+a.dataset.wheel); }));
  };
  const close = () => { cur = 0; hero.classList.remove("open"); pop(0); side.innerHTML = intro; $("#hubT").textContent = "10 elements, 54 expectations"; history.replaceState(null, "", "#/"); wireIntro(); };
  const wireIntro = () => { const b = $("#play"); if (b) b.onclick = () => playRings(svg); };
  svg.addEventListener("click", (e) => { const s = e.target.closest(".seg"); if (!s) return; const n = +s.dataset.el; n === cur ? close() : open(n); });
  svg.addEventListener("mouseover", (e) => { const s = e.target.closest(".seg"); if (!s || cur) return; const [a0, a1] = segA(+s.dataset.el), am = (a0 + a1) / 2; for (const p of svg.querySelectorAll(".seg")) p.style.transform = ""; s.classList.remove("in"); s.style.transform = `translate(${10 * Math.cos(am)}px,${10 * Math.sin(am)}px)`; });
  svg.addEventListener("mouseleave", () => { if (!cur) for (const p of svg.querySelectorAll(".seg")) p.style.transform = ""; });
  const onKey = (e) => { if (e.key === "Escape" && cur) close(); }; document.addEventListener("keydown", onKey);
  wireIntro();
  return { open, close };
}
function playRings(svg) {
  const months = []; for (let d = new Date(2025, 11, 1); d <= TODAY; d = new Date(d.getFullYear(), d.getMonth() + 1, 1)) months.push(new Date(d.getFullYear(), d.getMonth() + 1, 0)); months[months.length - 1] = TODAY;
  stopAll(); let i = 0;
  const step = () => { const t = paintRings(svg, months[i]); const r = $("#dread"); if (r) r.textContent = i === months.length - 1 ? "Today" : fmtM(months[i]); $("#hubD").textContent = `${t} written into documents`; };
  step(); timers.push(setInterval(() => { i++; if (i >= months.length) return stopAll(); step(); }, 900));
}

// ---------- automatic "today" cards: written by ONE from the data, no files needed ----------
function todayCards(max = 5) {
  const cards = [];
  const lti = MONTHLY.filter((r) => r.kpi_id === "LTI" && +r.value > 0).map((r) => r.month).sort().pop();
  if (lti) { const end = new Date(+lti.slice(0, 4), +lti.slice(5, 7), 0); const m = (TODAY.getFullYear() - end.getFullYear()) * 12 + TODAY.getMonth() - end.getMonth();
    cards.push({ icon: "data.kpi", colour: ECOL[9], big: m, unit: "months", text: `without a lost time injury. The last was in ${monthName(lti)}.`, href: "#/kpi/LTI" }); }
  for (const [id, words] of [["PROD-OIL", "crude oil produced per day"], ["PROD-GAS", "sales gas to the Gas Buyer per day"]]) { const s = kSeries(id); if (s.length) { const [m, v] = s[s.length - 1]; cards.push({ icon: id === "PROD-OIL" ? "eq.well" : "eq.pipeline", colour: ECOL[4], big: kFmt(id, v), unit: KDEF[id]?.unit, text: `${words} in ${monthName(m)}.`, href: `#/kpi/${id}` }); } }
  const d30 = new Date(TODAY - 30 * 864e5);
  const mc = MOCS.filter((m) => m.closed && toDate(m.closed) >= d30 && toDate(m.closed) <= TODAY).length; const mo = MOCS.filter((m) => !m.closed).length;
  cards.push({ icon: "mo.change", colour: ECOL[5], big: mo, unit: "changes", text: `in progress; ${mc} closed in the last 30 days.`, href: "#/el/5" });
  const ac = ACTIONS.filter((a) => a.closed && toDate(a.closed) >= d30 && toDate(a.closed) <= TODAY).length;
  cards.push({ icon: "mo.action", colour: ECOL[9], big: ac, unit: "actions", text: "closed in the last 30 days.", href: "#/el/9" });
  const di = DOCS.filter((d) => d.eff && d.eff >= d30 && d.eff <= TODAY).length;
  cards.push({ icon: "doc.generic", colour: ECOL[7], big: di, unit: "documents", text: "issued or revised in the last 30 days.", href: "#/library/list" });
  return `<div class="today">${cards.slice(0, max).map((c) => `<a class="tcard" href="${c.href}" style="--c:${c.colour}">${ico(c.icon, 30, { tip: false, colour: c.colour, badge: false })}<div><b>${c.big}</b><small>${esc(c.unit || "")}</small><p>${esc(c.text)}</p></div></a>`).join("")}</div>`;
}

// ---------- news ----------
const SITENAME = (c) => String(D.protocol.sites[c] || c).replace(/\s*\(.*\)$/, "");
const linkHref = (l) => ({ KPI: `#/kpi/${l.id}`, DOC: DOC[l.id] ? `#/doc/${l.id}` : "", PRS: `#/process/${l.id}`, CI: `#/ci/${l.id}`, RISK: `#/risk/${l.id}`, PERSON: `#/person/${l.id}`, EV: "" }[l.kind] ?? "");
function linkChip(l) {
  const label = l.kind === "KPI" ? KDEF[l.id]?.name || l.id : l.kind === "DOC" ? DOC[l.id]?.title || l.id : l.kind === "PERSON" ? PID[l.id]?.n || l.id : l.kind === "EV" ? EVBY[l.id]?.title || l.id : l.kind === "RISK" ? `${l.id} ${RISK[l.id]?.title || ""}` : l.id;
  const icon = { KPI: "data.kpi", DOC: DOC[l.id] ? `doc.${DOC[l.id].typeCode}` : "doc.generic", PRS: "mo.process", CI: "mo.improvement", EV: "mo.incident", RISK: "mo.risk", PERSON: "org.person" }[l.kind];
  const h = linkHref(l);
  return `<${h ? `a href="${h}"` : "span"} class="lchip">${ico(icon, 22, { tip: false, badge: false })}<span>${esc(label)}</span></${h ? "a" : "span"}>`;
}
const newsPic = (s, cls = "") => s.image ? `<img class="${cls}" src="${esc(s.image.src)}" alt="${esc(s.caption || "")}" loading="lazy">` : `<span class="npic-ico ${cls}" style="--c:${ECOL[s.element] || "#0B5563"}">${ico(s.element ? `oms.element.${s.element}` : "org.company", 54, { tip: false, badge: false })}</span>`;
const newsMeta = (s) => `<span class="nmeta">${s.element ? `<span class="edot" style="--c:${ECOL[s.element]}"></span>${SHORT[s.element]} · ` : ""}${s.site ? esc(SITENAME(s.site)) + " · " : ""}<time>${fmt(toDate(s.date))}</time></span>`;
function newsCard(s, kind = "card") {
  if (kind === "brief") return `<a class="nbrief" href="#/news/${s.id}">${newsMeta(s)}<b>${esc(s.title)}</b></a>`;
  if (kind === "row") return `<a class="nrow" href="#/news/${s.id}"><div class="npic">${newsPic(s)}</div><div>${newsMeta(s)}<h3>${esc(s.title)}</h3></div></a>`;
  return `<a class="ncard${kind === "lead" ? " lead" : ""}" href="#/news/${s.id}"><div class="npic">${newsPic(s)}</div><div class="ntx">${newsMeta(s)}<h3>${esc(s.title)}</h3>${s.standfirst ? `<p>${esc(s.standfirst)}</p>` : ""}</div></a>`;
}
function newsStrip(n = 3) {
  const top = NEWS.filter((s) => s.importance <= 2).slice(0, n); if (!top.length) return "";
  return `<div class="sechead"><h2>Latest news</h2><a href="#/news">All news →</a></div><div class="nstrip">${top.map((s) => newsCard(s)).join("")}</div>`;
}

route(/^\/news$/, () => {
  const lead = NEWS.find((s) => s.importance === 1) || NEWS[0];
  const feats = NEWS.filter((s) => s !== lead && s.importance <= 2);
  const briefs = NEWS.filter((s) => s !== lead && s.importance === 3);
  page(null, head("News", `Stories from around ACE. Each story is one file in <code>${PACKP}news/</code>, written in Word or Markdown.`, "Company") + todayCards() + `
  <div class="ngrid">
    <div>${lead ? newsCard(lead, "lead") : `<p class="muted">No stories yet. Drop a story file into ${PACKP}news/.</p>`}
      <div class="nfeat">${feats.map((s) => newsCard(s)).join("")}</div></div>
    <aside class="nside"><div class="panel"><h2>In brief</h2>${briefs.map((s) => newsCard(s, "brief")).join("") || `<p class="small muted">Nothing in brief.</p>`}</div>
      <div class="panel"><h2>Recent wins</h2>${HL.slice(0, 4).map((h) => `<a class="nbrief" href="${h.kpi ? `#/kpi/${h.kpi}` : `#/wheel/${h.element}`}"><span class="nmeta"><span class="edot" style="--c:${ECOL[h.element]}"></span>${SHORT[h.element]} · <time>${fmt(toDate(h.date))}</time></span><b>${esc(h.title)}</b></a>`).join("")}</div></aside>
  </div>`);
});
route(/^\/news\/([\w-]+)$/, (id) => {
  const s = NEWSBY[id]; if (!s) return go404();
  const more = NEWS.filter((x) => x.id !== id).slice(0, 3);
  const kpis = s.links.filter((l) => l.kind === "KPI" && KDEF[l.id]); const other = s.links.filter((l) => !(l.kind === "KPI" && KDEF[l.id]));
  page(s.element || null, `<article class="story">
    <div class="crumb"><a href="#/news">News</a></div>
    ${newsMeta(s)}<h1 class="display">${esc(s.title)}</h1>${s.standfirst ? `<p class="lede">${esc(s.standfirst)}</p>` : ""}
    ${s.image ? `<figure class="shero"><img src="${esc(s.image.src)}" alt="${esc(s.caption || "")}">${s.caption ? `<figcaption>${esc(s.caption)}</figcaption>` : ""}</figure>` : ""}
    <div class="sbody">${s.html}</div>
    ${s.author ? `<p class="small muted">${esc(s.author)}</p>` : ""}
    ${kpis.length ? `<h2 style="margin-top:22px">The numbers</h2><div class="pgrid">${kpis.map((l) => pulseCard(l.id)).join("")}</div>` : ""}
    ${other.length ? `<h2 style="margin-top:22px">Related</h2><div class="lchips">${other.map(linkChip).join("")}</div>` : ""}
    <p class="small muted sfile">${s.format === "word" ? "Written in Word" : "Written in Markdown"}: <code>${PACKP}news/${esc(s.id)}.${s.format === "word" ? "docx" : "md"}</code></p>
  </article>
  ${more.length ? `<div class="sechead"><h2>More news</h2><a href="#/news">All news →</a></div><div class="nstrip">${more.map((x) => newsCard(x)).join("")}</div>` : ""}`);
});

// ---------- KPI pages ----------
function bigChart(id, site = "ACE") {
  const s = kSeries(id, site); if (s.length < 2) return `<p class="muted">Not enough data to draw yet.</p>`;
  const W = 820, H = 280, L = 48, R = 14, T = 14, B = 30; const d = KDEF[id]; const n = +d.element || 0; const col = n ? ECOL[n] : "#5B6B73";
  const years = [...new Set(s.map((p) => p[0].slice(0, 4)))];
  const tg = years.map((y) => [y, kTarget(id, y, site) || (site !== "ACE" ? kTarget(id, y) : null)]).filter(([, t]) => t && t.value !== "" && t.operator);
  const v = s.map((p) => p[1]); const all = [...v, ...tg.map(([, t]) => +t.value)]; let lo = Math.min(0, ...all), hi = Math.max(...all); if (d.unit === "%") { lo = Math.max(0, Math.min(...all) - 5); hi = Math.min(100, Math.max(...all) + 3); } if (+(d.decimals ?? 1) === 0 && hi - lo < 4) hi = lo + 4; if (hi === lo) hi = lo + 1;
  const sx = (i) => L + (i / (s.length - 1)) * (W - L - R), sy = (x) => T + (1 - (x - lo) / (hi - lo)) * (H - T - B);
  let g = "";
  for (let k = 0; k <= 4; k++) { const val = lo + (hi - lo) * k / 4; g += `<line x1="${L}" x2="${W - R}" y1="${sy(val)}" y2="${sy(val)}" stroke="#E8EDEF"/><text x="${L - 8}" y="${sy(val) + 4}" text-anchor="end" class="ax">${kFmt(id, val)}</text>`; }
  years.forEach((y) => { const i = s.findIndex((p) => p[0].startsWith(y)); g += `<line x1="${sx(i)}" x2="${sx(i)}" y1="${T}" y2="${H - B}" stroke="#E8EDEF"/><text x="${sx(i) + 4}" y="${H - 10}" class="ax">${y}</text>`; });
  for (const [y, t] of tg) { const i0 = s.findIndex((p) => p[0].startsWith(y)); let i1 = s.length - 1 - [...s].reverse().findIndex((p) => p[0].startsWith(y)); if (i1 < s.length - 1) i1++;
    g += `<line x1="${sx(i0)}" x2="${sx(i1)}" y1="${sy(+t.value)}" y2="${sy(+t.value)}" stroke="#4E5F68" stroke-width="1.6" stroke-dasharray="6 4" data-tip="<b>${y} target ${esc(t.target)}</b>${esc(t.basis || "")}"/><text x="${sx(i1) - 4}" y="${sy(+t.value) - 5}" text-anchor="end" class="ax">${y} target ${esc(t.target)}</text>`; }
  const path = v.map((x, i) => `${i ? "L" : "M"}${sx(i).toFixed(1)},${sy(x).toFixed(1)}`).join(" ");
  g += `<path d="${path} L${sx(v.length - 1)},${H - B} L${L},${H - B} Z" fill="${col}" opacity=".08"/><path d="${path}" fill="none" stroke="${col}" stroke-width="2.4" stroke-linejoin="round"/>`;
  const notes = KNOTE.filter((x) => x.kpi_id === id && x.site === site);
  s.forEach(([m, x], i) => { const nt = notes.find((z) => z.month === m); g += `<circle cx="${sx(i)}" cy="${sy(x)}" r="${nt ? 6 : 3}" fill="${nt ? "#fff" : col}" stroke="${col}" stroke-width="${nt ? 2.5 : 0}" data-tip="<b>${monthName(m)}: ${kFmt(id, x)} ${esc(kUnit(id))}</b>${nt ? esc(nt.note) : ""}"/>`; });
  // moments from the pack's timeline that name this measure: a marker on their month, linking to the story
  for (const mo of momentsFor("KPI:" + id, site)) { const i = s.findIndex((p) => p[0] === mo.date.slice(0, 7)); if (i < 0) continue; const c = TONEC[mo.tone] || TONEC.neutral; const x = sx(i).toFixed(1);
    g += `<a class="tlmark" href="${mo.story ? `#/news/${mo.story}` : `#/scenario/${PACKID}`}"><line x1="${x}" x2="${x}" y1="${T}" y2="${H - B}" stroke="${c}" stroke-width="1.6" stroke-dasharray="3 3" data-tip="<b>${esc(fmt(toDate(mo.date)))}: ${esc(mo.title)}</b>${esc(mo.story ? "Click for the story" : mo.summary || "")}"/><path d="M${x} ${T - 2} l6 7 -6 7 -6 -7z" fill="${c}" data-tip="<b>${esc(fmt(toDate(mo.date)))}: ${esc(mo.title)}</b>${esc(mo.story ? "Click for the story" : mo.summary || "")}"/></a>`; }
  return `<svg class="bigchart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(d.name)} by month">${g}</svg>`;
}
route(/^\/kpi\/([A-Z0-9-]+)(?:\/([A-Z]{3}))?$/, (id, site = "ACE") => {
  const d = KDEF[id]; if (!d) return go404(); const n = +d.element || 0; const k = kStatus(id, site); const [conf, why] = kConfidence(id);
  const sites = kSites(id); const owner = PBY[nameOf(d.owner)]; const tg = KTGT.filter((t) => t.kpi_id === id).sort((a, b) => b.year.localeCompare(a.year));
  const notes = KNOTE.filter((x) => x.kpi_id === id).sort((a, b) => b.month.localeCompare(a.month));
  const stories = NEWS.filter((s) => s.links.some((l) => l.kind === "KPI" && l.id === id)); const wins = HL.filter((h) => h.kpi === id);
  page(n || null, head(esc(d.name), `${esc(d.category)} · ${d.family ? esc(d.family) + " · " : ""}${d.oms_tag ? `<a href="#/exp/${d.oms_tag}">OMS ${d.oms_tag}</a>` : "not tied to an expectation"}`, `<a href="#/kpis">KPIs</a>`) + `
  <div class="kpage">
    <div class="panel">${sites.length > 1 ? `<div class="sitetabs">${sites.map((x) => `<a href="#/kpi/${id}${x === "ACE" ? "" : "/" + x}" ${x === site ? 'aria-current="page"' : ""}>${x === "ACE" ? "Company" : esc(SITENAME(x))}</a>`).join("")}</div>` : ""}
      ${bigChart(id, site)}<p class="small muted">Dashed lines: the target for each year. Circled points carry a note; hover to read it.</p></div>
    <div class="stack">
      <div class="panel kbig" style="--c:${STC[k.st]}"><div class="small muted">${k.month ? monthName(k.month) : ""}${site !== "ACE" ? " · " + esc(SITENAME(site)) : ""}</div><b>${kFmt(id, k.v)}</b><small>${esc(kUnit(id))}</small><div class="kst">${stDot(k.st, 12)} ${STW[k.st]}${k.t ? ` · target ${esc(k.t.target)}` : ""}</div></div>
      <div class="panel"><h3>Targets and why they were set</h3>${tg.length ? tg.map((t) => `<p class="small"><b>${t.year}${t.site !== "ACE" ? " " + esc(t.site) : ""}: ${esc(t.target)}</b><br>${esc(t.basis)}${t.set_by ? `. Set by ${esc(nameOf(t.set_by))}` : ""}${t.objective_id ? ` (${esc(t.objective_id)})` : ""}.</p>`).join("") : `<p class="small muted">No target recorded.</p>`}</div>
      <div class="panel"><h3>Where the number comes from</h3><p class="small">${esc(d.source || "Not recorded")}</p>
        <p class="small"><b>Owner</b> ${owner ? personLink(owner) : esc(d.owner)}<br><b>Better</b> ${d.better === "up" ? "higher" : "lower"} · <b>Updated</b> ${esc(d.frequency || "monthly")}<br><b>Data confidence</b> <span data-tip="${esc(why)}">${conf}</span></p>
        <p class="small muted">File: <code>${PACKP}kpi/history/${esc(id)}.csv</code></p></div>
    </div></div>
  ${notes.length ? `<div class="panel" style="margin-top:16px"><h2>Notes</h2><ul class="feed">${notes.map((x) => `<li><time>${monthName(x.month)}</time><span>${esc(x.note)}${x.site !== "ACE" ? ` <span class="muted">(${esc(SITENAME(x.site))})</span>` : ""}</span></li>`).join("")}</ul></div>` : ""}
  ${wins.length ? `<h2 style="margin-top:20px">Wins</h2><div class="wlist">${wins.map(winCard).join("")}</div>` : ""}
  ${stories.length ? `<div class="sechead"><h2>In the news</h2></div><div class="nstrip">${stories.slice(0, 3).map((s) => newsCard(s)).join("")}</div>` : ""}`);
});
route(/^\/kpis$/, () => {
  const all = Object.values(KDEF); const cnt = { good: 0, warn: 0, bad: 0, none: 0 }; for (const d of all) cnt[kStatus(d.kpi_id).st]++;
  page(null, head("KPIs", `${all.length} measures, one file each in <code>${PACKP}kpi/history/</code>. Green, amber and red compare the latest month with this year's target.`, `<a href="#/performance">Performance</a>`,
    `<div class="kcount">${["good", "warn", "bad", "none"].map((s) => `<span>${stDot(s, 11)} ${cnt[s]} ${STW[s].toLowerCase()}</span>`).join("")}</div>`) +
  [...ELS.map((e) => [e.id, all.filter((d) => +d.element === e.id)]), [0, all.filter((d) => !+d.element)]].filter(([, l]) => l.length).map(([n, l]) =>
    `<div class="sechead"><h2>${n ? `<span class="edot" style="--c:${ECOL[n]}"></span>${n}. ${esc(EL[n].title)}` : "Business measures"}</h2>${n ? `<a href="#/wheel/${n}">Open on the wheel →</a>` : ""}</div><div class="pgrid wide">${l.map((d) => pulseCard(d.kpi_id)).join("")}</div>`).join(""));
});


// ---------- company realities (data packs) and their timelines (ONE Data Standard Part G) ----------
const TL = (D.timeline || []).slice().sort((a, b) => a.date < b.date ? -1 : 1);
const TONEC = { good: "#2E8B57", bad: "#C8402F", warning: "#D98B19", neutral: "#7D8D95" };
const momentsFor = (link, site = "ACE") => TL.filter((m) => m.links.includes(link) && (site === "ACE" || m.site === site || m.site === "ACE" || m.site === "HOF"));
const TYPEN = { incident: "Incident", operations: "Operations", improvement: "Improvement", company: "Company", warning: "Warning sign", milestone: "Milestone", market: "Market" };
route(/^\/scenarios$/, () => {
  page(null, head("Company realities", "The same company, the same people and the same documents, living through different years. Each reality is a data pack: registers, KPIs, process records, news and a timeline. Choose one to see the whole site through it. The choice is kept in this browser; the picker under the logo does the same.", `<a href="#/company">Company</a>`) + `
  <div class="pcards">${PACKS.map((p) => `<div class="panel${p.id === PACKID ? " on" : ""}"><h2>${esc(p.name)}${p.reference ? ' <span class="muted small">reference</span>' : ""}</h2><p>${esc(p.description)}</p>
    <p class="small muted">${p.reference ? "Hand-built history" : "Simulated, January 2024 to October 2026"} · ${plural(p.stories, "story", "stories")} · ${plural(p.moments, "timeline moment")}</p>
    ${p.id === PACKID ? `<p><b>On show now.</b> <a href="#/scenario/${p.id}">${p.guide ? "Read the guide and timeline" : "See its timeline"} →</a></p>` : `<p><button class="btn" onclick="ONE_SETPACK('${p.id}')">Show this reality</button></p>`}</div>`).join("")}</div>`);
});
route(/^\/scenario\/([\w-]+)$/, (id) => {
  const p = PACKS.find((x) => x.id === id);
  if (!p) return page(null, head("Not found", "There is no company reality called " + esc(id) + ".", `<a href="#/scenarios">Company realities</a>`));
  if (id !== PACKID) return page(null, head(esc(p.name), esc(p.description), `<a href="#/company">Company</a> / <a href="#/scenarios">Company realities</a>`) + `<div class="panel"><p>This reality is not on show. Load it to see its timeline and the site through it.</p><button class="btn" onclick="ONE_SETPACK('${p.id}')">Show this reality</button></div>`);
  const years = [...new Set(TL.map((m) => m.date.slice(0, 4)))];
  const row = (m) => `<li><time class="small muted">${esc(fmt(toDate(m.date)))}</time><span class="mdot" style="background:${TONEC[m.tone] || TONEC.neutral}" title="${esc(m.tone)}"></span><div>${m.story ? `<a href="#/news/${m.story}"><b>${esc(m.title)}</b></a>` : `<b>${esc(m.title)}</b>`}
    <div class="small muted">${esc(TYPEN[m.type] || m.type)} · ${esc(m.site === "ACE" ? "Company" : SITENAME(m.site))}${m.links.filter((l) => l.startsWith("KPI:")).map((l) => ` · <a href="#/kpi/${l.slice(4)}">${esc(KDEF[l.slice(4)]?.name || l.slice(4))}</a>`).join("")}</div></div></li>`;
  const G = D.guide;
  page(null, head(esc(p.name), esc(p.description), `<a href="#/company">Company</a> / <a href="#/scenarios">Company realities</a>`) + `
  ${G ? `<div class="panel guide"><div class="mdbody">${G.html}</div>${G.behind ? `<details class="behind"><summary>Show what is really happening (the answer key)</summary><div class="mdbody">${G.behind}</div></details>` : ""}
    <p class="small muted" style="margin-top:12px">Guide: <code>${PACKP}guide.md</code>, written from this reality's results.</p></div>` : ""}
  <div class="panel"><h2>Timeline</h2><p class="small muted">${plural(TL.length, "moment")} from <code>${PACKP}timeline/moments.csv</code>. Green went well, red went badly, amber is a warning sign. A title with a link has a news story. The same moments mark the KPI charts.</p>
  ${TL.length ? years.map((y) => `<h3>${y}</h3><ul class="mlist">${TL.filter((m) => m.date.startsWith(y)).map(row).join("")}</ul>`).join("") : `<p class="muted">This pack has no timeline yet.</p>`}</div>`);
});
