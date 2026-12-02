"""Spec 7.12 and ONE Data Standard Part E: the timeline of a pack.

timeline/moments.csv       one row per newsworthy moment (what charts and dashboards annotate)
timeline/briefs/<id>.md    a short factual brief per moment (what the news writer and the scenario guides draw on)

Moments come from four sources, all decided by rules, so every pack is annotated the same way:
  plant      a storyline beat from the scenario (always disclosed)
  scenario   a visible scenario change (a budget cut, a campaign, a process revision, a new field)
  event      a serious recorded event (lost time injury, Tier 1 or 2, a spill of a barrel or more)
  kpi        a headline measure crossing its target and staying there three months (good or bad)
Links use the same TYPE:ID form as the news stories: KPI:, PRS:, EV:, RSK:, MOC:, CI:."""
import collections, datetime as dt, os
from .util import D, ym, write_csv, months

COLS = ["moment_id", "date", "type", "importance", "tone", "site", "element", "title", "summary", "links", "brief", "source", "story"]
EVENT_KPI = {"Lost time injury": "LTI", "PSE Tier 1": "PSE-T1", "PSE Tier 2": "PSE-T2", "Spill": "SPILL-BBL", "Near miss": "NEAR-MISS",
             "Medical treatment": "MTC", "Restricted work": "RWC", "IOW excursion": "IOW-EXC", "SCE test failure": "SCE-FAIL",
             "Deviation": "DEFERRALS", "Inspection": "INSP-DONE", "Measurement error": "ALLOC-IMB", "Weather shut-in": "PROD-OIL", "Well integrity": "PROD-OIL"}
GOOD = {"up": "≥", "down": "≤"}


def _kpi_defs(w):
    return {d["kpi_id"]: d for d in w.kpi_defs}


def _val(w, kpi, mo, site="ACE"):
    v = w.kpi.get((kpi, site), {}).get(mo)
    if v is None and site == "ACE":
        vs = [s.get(mo) for (k, st), s in w.kpi.items() if k == kpi and st != "ACE" and s.get(mo) is not None]
        v = sum(vs) if vs else None
    return v


def build(w):
    defs = _kpi_defs(w); out = []
    mlist = [ym(m) for m in months(w.start, w.kpi_end)]
    first, last = w.start, w.end
    inrange = lambda d: first <= d <= last
    # ---- plants (storyline beats)
    for p in w.plants:
        if p.get("plant") != "event": continue
        e = p.get("_event") or {}
        d = D(p["date"])
        if not inrange(d): continue
        k = EVENT_KPI.get(p["type"])
        links = [f"EV:{e.get('event_id')}"] if e.get("event_id") else []
        links += [f"RSK:{r.strip()}" for r in (p.get("risk_ids") or "").split(";") if r.strip()]
        if k: links.append(f"KPI:{k}")
        if p.get("_moc"): links.append(f"MOC:{p['_moc']}")
        sev = int(p.get("severity") or 2)
        out.append(dict(date=d, type="incident" if p["type"] not in ("Inspection", "Deviation", "Weather shut-in", "Measurement error") else "operations",
                        importance=3 if sev >= 4 or p["type"] in ("PSE Tier 1", "PSE Tier 2") else 2, tone="bad" if p["type"] != "Inspection" else "neutral",
                        site=p["site"], element=defs.get(k, {}).get("element", ""), title=p.get("title", p["type"]), summary=p.get("summary") or f"{p['type']} at {p['site']}: {p.get('title', '')}",
                        links=links, source="plant", why=p.get("should_cause", ""), view=p.get("view", ""), kpi=k, cause=p.get("note", "")))
    # ---- visible scenario changes
    for c in w.scn.get("changes", []):
        mo = c.get("moment")
        if not mo: continue
        d = D(c.get("date") or (c["from"] + "-01"))
        if not inrange(d): continue
        out.append(dict(date=d, type=mo.get("type", "company"), importance=mo.get("importance", 2), tone=mo.get("tone", "neutral"), site=mo.get("site", "HOF"),
                        element=mo.get("element", ""), title=mo["title"], summary=mo.get("summary", c.get("note", "")), public=bool(mo.get("summary")), links=mo.get("links", []), source="scenario",
                        why=c.get("should_cause", ""), view=c.get("view", ""), kpi=next((l[4:] for l in mo.get("links", []) if l.startswith("KPI:")), ""),
                        cause=c.get("note", "")))
    # ---- serious recorded events
    planted = {id(p.get("_event")) for p in w.plants if p.get("_event")}
    for e in w.events_rec:
        if id(e) in planted or not inrange(e["date"]) or not e.get("event_id"): continue
        big = e["type"] in ("Lost time injury", "PSE Tier 1", "PSE Tier 2") or (e.get("spill_bbl") not in ("", None) and float(e["spill_bbl"]) >= 1)
        if not big: continue
        k = EVENT_KPI.get(e["type"], "")
        links = [f"EV:{e['event_id']}"] + [f"RSK:{r.strip()}" for r in (e.get("risk_ids") or "").split(";") if r.strip()] + ([f"KPI:{k}"] if k else [])
        out.append(dict(date=e["date"], type="incident", importance=3 if e["type"] in ("PSE Tier 1", "Lost time injury") else 2, tone="bad", site=e["site"],
                        element=defs.get(k, {}).get("element", ""), title=f"{e['type']} at {e['site']}: {e['title']}", summary=e["title"], links=links,
                        source="event", why="", view="Events and actions", kpi=k, cause=""))
    # ---- headline measures crossing their target and staying there three months
    tg = {}
    for t in w.state.get("targets", []):
        if t.get("site", "ACE") in ("ACE", "") and t.get("value"):
            try: tg[(t["kpi_id"], t["year"])] = (t.get("operator", ""), float(t["value"]))
            except ValueError: pass
    def okv(kid, mo):
        t = tg.get((kid, mo[:4])); v = _val(w, kid, mo)
        if not t or v is None: return None
        op, tv = t
        return (v >= tv) if op in ("≥", ">") else (v <= tv) if op in ("≤", "<") else (v == tv) if op == "=" else None
    for kid, d in defs.items():
        if d.get("headline", "").strip().lower() not in ("yes", "1", "true", "y"): continue
        series = [(mo, okv(kid, mo)) for mo in mlist]
        series = [(mo, ok) for mo, ok in series if ok is not None]
        for i2 in range(1, len(series) - 2):
            mo, ok = series[i2]
            if ok == series[i2 - 1][1] or series[i2 + 1][1] != ok or series[i2 + 2][1] != ok: continue
            op, tv = tg[(kid, mo[:4])]
            out.append(dict(date=D(mo + "-01"), type="milestone" if ok else "warning", importance=2, tone="good" if ok else "bad", site="ACE",
                            element=d.get("element", ""), title=f"{d['name']} {'back on' if ok else 'off'} target",
                            summary=f"{d['name']} {'met' if ok else 'missed'} its {mo[:4]} target ({op} {tv:g} {d.get('unit', '')}) from {["January","February","March","April","May","June","July","August","September","October","November","December"][int(mo[5:]) - 1]} {mo[:4]} and stayed {'on' if ok else 'off'} it for three months.",
                            links=[f"KPI:{kid}"], source="kpi", why="", view=f"KPI page {kid}", kpi=kid, cause=""))
    # ---- ids, briefs
    out.sort(key=lambda x: (x["date"], -x["importance"]))
    seq = collections.Counter()
    for m in out:
        seq[m["date"].year] += 1; m["moment_id"] = f"MOM-{m['date'].year}-{seq[m['date'].year]:03d}"
        m["brief"] = f"timeline/briefs/{m['moment_id']}.md"
    return out


def _figures(w, kpi, d):
    if not kpi or (kpi, "ACE") not in w.kpi and not any(k == kpi for (k, s) in w.kpi): return ""
    mo = ym(d); ms = [ym(m) for m in months(w.start, w.kpi_end)]
    if mo not in ms: return ""
    i = ms.index(mo); pick = [ms[j] for j in (i - 3, i - 1, i, i + 1, i + 3) if 0 <= j < len(ms)]
    defs = _kpi_defs(w); dd = defs.get(kpi, {})
    rows = [f"| {m} | {_val(w, kpi, m):g} |" for m in pick if _val(w, kpi, m) is not None]
    if not rows: return ""
    return f"\n**{dd.get('name', kpi)}** ({dd.get('unit', '')}), company total:\n\n| Month | Value |\n|---|---:|\n" + "\n".join(rows) + "\n"


def write(w, root):
    ms = build(w)
    from . import news
    w.news_counts = news.write(w, root, ms)   # stories and highlights, each naming its moment
    tdir = os.path.join(root, "timeline"); bdir = os.path.join(tdir, "briefs"); os.makedirs(bdir, exist_ok=True)
    rows = []
    for m in ms:
        rows.append(dict(moment_id=m["moment_id"], date=m["date"].isoformat(), type=m["type"], importance=m["importance"], tone=m["tone"], site=m["site"],
                         element=m["element"], title=m["title"], summary=m["summary"], links="; ".join(m["links"]), brief=m["brief"], source=m["source"], story=m.get("story", "")))
        text = f"""---
moment: {m['moment_id']}
date: {m['date'].isoformat()}
type: {m['type']}
importance: {m['importance']}
tone: {m['tone']}
site: {m['site']}
element: {m['element']}
links: [{', '.join(m['links'])}]
source: {m['source']}
---
# {m['title']}

{m['summary']}
{_figures(w, m.get('kpi'), m['date'])}"""
        if m.get("why") or m.get("view") or m.get("cause"):
            text += "\n## Behind the scenario (answer key, not visible to the company)\n\n"
            if m.get("cause"): text += f"- **Cause in the scenario:** {m['cause']}\n"
            if m.get("why"): text += f"- **Should cause:** {m['why']}\n"
            if m.get("view"): text += f"- **Where ONE should show it:** {m['view']}\n"
        open(os.path.join(bdir, m["moment_id"] + ".md"), "w", encoding="utf-8").write(text)
    write_csv(os.path.join(tdir, "moments.csv"), rows, COLS)
    return len(rows)
