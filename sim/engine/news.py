"""Spec 7.12 news writer: turns a pack's moments into company news stories and highlights, in the ONE Data Standard formats
(Part D news, Part B highlights), with pictures in news/images and highlights/images.

Only what the company would publish is written: the answer key (Behind the scenario) is never used in a story.
Every story names its moment (front matter `moment:`), and the moment row records the story file.
Writing is rule-based and uses only the moment's facts and the pack's own figures, so the stories never contradict the data."""
import datetime as dt, os, re, shutil
from .util import D, ym, months
from .timeline import _val

SCENES = {"PAP": "pommerac-dawn.svg", "CHB": "pommerac-dawn.svg", "SAP": "pommerac-dawn.svg", "CPF": "cpf-dusk.svg", "PLB": "shore-base.svg",
          "LND": "community-day.svg", "HOF": "one-live.svg", "ACE": "one-live.svg"}
SITE_NAME = {"PAP": "Pommerac A", "CHB": "Chenet B", "SAP": "Sapote A", "CPF": "the Central Processing Facility", "PLB": "the Point Lisas shore base",
             "LND": "the Soursop land leases", "HOF": "head office", "ACE": "ACE"}
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
day = lambda d: f"{d.day} {MON[d.month - 1]} {d.year}"
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48].rstrip("-")


def _author(w):
    for p in w.people:
        if p["Full Name"] == "Ryan Ramsaran": return f"Ryan Ramsaran — {p['Job Title']}"
    return "ACE Communications"


def _fmt(v, dec):
    if v is None: return "–"
    return f"{v:,.{dec}f}" if dec else f"{v:,.0f}"


def _chart_svg(w, kpi, d, title, defs):
    """A 1600 x 900 picture: the measure 12 months either side of the moment, the moment marked, the target as a dashed line."""
    ms = [ym(m) for m in months(w.start, w.kpi_end)]
    mo = ym(d)
    if mo not in ms: return None
    i = ms.index(mo); span = ms[max(0, i - 12): i + 13]
    vals = [(m, _val(w, kpi, m)) for m in span]; vals = [(m, v) for m, v in vals if v is not None]
    if len(vals) < 4: return None
    dd = defs.get(kpi, {}); dec = int(dd.get("decimals") or 0)
    lo = min(v for _, v in vals); hi = max(v for _, v in vals)
    tg = [t for t in w.state.get("targets", []) if t["kpi_id"] == kpi and t["year"] == mo[:4] and t.get("site", "ACE") in ("ACE", "") and t.get("value")]
    tv = None
    if tg:
        try: tv = float(tg[0]["value"]); lo = min(lo, tv); hi = max(hi, tv)
        except ValueError: tv = None
    if lo >= 0: lo = 0.0                      # counts and volumes start at zero
    if dec == 0 and hi - lo < 4: hi = lo + 4   # whole-number scale for small counts
    if hi == lo: hi = lo + 1
    hi += (hi - lo) * 0.08
    X0, X1, Y0, Y1 = 140, 1500, 220, 760
    sx = lambda j: X0 + (X1 - X0) * j / (len(vals) - 1)
    sy = lambda v: Y1 - (Y1 - Y0) * (v - lo) / (hi - lo)
    pts = " ".join(f"{sx(j):.1f},{sy(v):.1f}" for j, (_, v) in enumerate(vals))
    k = next((j for j, (m, _) in enumerate(vals) if m == mo), None)
    g = [f'<rect width="1600" height="900" fill="#F6F8F9"/>', f'<rect width="1600" height="150" fill="#0B5563"/>',
         f'<text x="70" y="70" font-family="IBM Plex Sans, Segoe UI, sans-serif" font-size="30" fill="#BFE0E6">{_e(dd.get("name", kpi))} ({_e(dd.get("unit", ""))})</text>',
         f'<text x="70" y="118" font-family="IBM Plex Sans, Segoe UI, sans-serif" font-size="40" font-weight="600" fill="#FFFFFF">{_e(title[:70])}</text>']
    for t in range(5):
        v = lo + (hi - lo) * t / 4; y = sy(v)
        g.append(f'<line x1="{X0}" x2="{X1}" y1="{y:.1f}" y2="{y:.1f}" stroke="#DDE4E7" stroke-width="2"/>')
        g.append(f'<text x="{X0 - 16}" y="{y + 10:.1f}" text-anchor="end" font-family="IBM Plex Sans, sans-serif" font-size="26" fill="#7D8D95">{_fmt(v, dec)}</text>')
    if tv is not None:
        g.append(f'<line x1="{X0}" x2="{X1}" y1="{sy(tv):.1f}" y2="{sy(tv):.1f}" stroke="#7D8D95" stroke-width="3" stroke-dasharray="14 10"/>')
        g.append(f'<text x="{X1}" y="{sy(tv) - 12:.1f}" text-anchor="end" font-family="IBM Plex Sans, sans-serif" font-size="24" fill="#4E5F68">target {tg[0].get("operator", "")} {_fmt(tv, dec)}</text>')
    if k is not None:
        g.append(f'<rect x="{sx(k) - 3:.1f}" y="{Y0 - 20}" width="6" height="{Y1 - Y0 + 20}" fill="#C8402F" opacity=".35"/>')
    g.append(f'<polyline points="{pts}" fill="none" stroke="#0B5563" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>')
    for j, (m, v) in enumerate(vals):
        g.append(f'<circle cx="{sx(j):.1f}" cy="{sy(v):.1f}" r="{11 if j == k else 6}" fill="{"#C8402F" if j == k else "#0B5563"}"/>')
        if j % 3 == 0 or j == k:
            g.append(f'<text x="{sx(j):.1f}" y="{Y1 + 50}" text-anchor="middle" font-family="IBM Plex Sans, sans-serif" font-size="24" fill="#4E5F68">{MON[int(m[5:]) - 1][:3]} {m[2:4]}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900">{"".join(g)}</svg>'


def _e(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _around(w, kpi, d, defs):
    """'from X in <month> to Y in <month>' using the measure three months before and three after."""
    ms = [ym(m) for m in months(w.start, w.kpi_end)]; mo = ym(d)
    if mo not in ms or not kpi: return ""
    i = ms.index(mo); a = ms[max(0, i - 3)]; b = ms[min(len(ms) - 1, i + 3)]
    va, vb = _val(w, kpi, a), _val(w, kpi, b)
    if va is None or vb is None or a == b or round(va, 3) == round(vb, 3): return ""
    dd = defs.get(kpi, {}); dec = int(dd.get("decimals") or 0); unit = "" if dd.get("unit", "") in ("count", "") else " " + dd["unit"]
    return f"{dd.get('name', kpi)} went from {_fmt(va, dec)}{unit} in {MON[int(a[5:]) - 1]} {a[:4]} to {_fmt(vb, dec)}{unit} in {MON[int(b[5:]) - 1]} {b[:4]}."


def _public(m, site, d):
    """The standfirst a company writer would use. Scenario notes (the answer key) are never used."""
    if m["source"] == "scenario" and not m.get("public"):
        return {"improvement": f"A change to the way we work, in place from {MON[d.month - 1]} {d.year}.",
                "operations": f"News from {site}, {MON[d.month - 1]} {d.year}.", "market": f"Market news, {MON[d.month - 1]} {d.year}.",
                "company": f"What the plan for {d.year} means for ACE."}.get(m["type"], f"{MON[d.month - 1]} {d.year}.")
    return m["summary"]


def _story(w, m, defs, ev_actions):
    """Title, standfirst and body for one moment, by type."""
    d = m["date"]; site = SITE_NAME.get(m["site"], m["site"]); kpi = m.get("kpi") or ""
    title = m["title"].split(":")[-1].strip() if m["source"] == "event" else m["title"]
    title = title[0].upper() + title[1:] if title else m["title"]
    fig = _around(w, kpi, d, defs)
    acts = ev_actions.get(next((l[3:] for l in m["links"] if l.startswith("EV:")), ""), [])
    t = m["type"]
    if t == "incident":
        stand = f"Reported at {site} on {day(d)}. The investigation is under way."
        body = [f"The area was made safe and the people involved were looked after. The event has been reported and logged in the incident register{(' as ' + next(l for l in m['links'] if l.startswith('EV:'))[3:]) if any(l.startswith('EV:') for l in m['links']) else ''}."]
        if acts:
            body.append(f"{len(acts)} action{'s' if len(acts) > 1 else ''} came out of the first review:")
            body[-1] += "\n\n" + "\n".join([f"- {a['title']} ({a['owner'].split(' — ')[0]}, due {day(a['due'])})" for a in acts[:5]])
        if any(l.startswith("MOC:") for l in m["links"]):
            body.append(f"A management of change ({next(l for l in m['links'] if l.startswith('MOC:'))[4:]}) has been raised to put the lasting fix in place.")
        if fig: body.append(fig)
        body.append("Lessons will be shared with every site when the investigation closes. If you see something similar, stop the job and report it.")
    elif t in ("operations", "market"):
        stand = _public(m, site, d)
        body = [f"{m['title']}."] + ([fig] if fig else []) + ["Thanks to the crews and contractors who made it happen safely."] if m["tone"] == "good" else [f"{m['title']}."] + ([fig] if fig else [])
    elif t == "improvement":
        stand = _public(m, site, d)
        body = [f"{m['title']}."]
        prs = [l[4:] for l in m["links"] if l.startswith("PRS:")]
        if prs: body.append(f"The change is written into the process ({', '.join(prs)}), so the new way of working is the standard way.")
        if fig: body.append(fig)
        body.append("Ideas like this come from the people doing the work. Raise yours through the continuous improvement register.")
    elif t == "company":
        stand = _public(m, site, d)
        body = [f"{m['title']}.", "Managers will brief their teams on what this means for each site and function."] + ([fig] if fig else [])
    elif t == "warning":
        stand = m["summary"]
        body = [f"{fig} " if fig else "", "The owner of the measure is looking at what is behind it and will report to the leadership team."] if m["tone"] != "good" else [fig or m["summary"]]
        body = [b for b in body if b.strip()]
    else:
        stand = m["summary"]; body = [m["summary"]] + ([fig] if fig else [])
    return title, stand, body


def write(w, root, moments):
    """Write news/ and highlights/ for the pack from its moments; returns (stories, highlights)."""
    defs = {d["kpi_id"]: d for d in w.kpi_defs}
    ndir = os.path.join(root, "news"); hdir = os.path.join(root, "highlights")
    for d_ in (ndir, hdir):
        shutil.rmtree(d_, ignore_errors=True); os.makedirs(os.path.join(d_, "images"))
    scenes = os.path.join(w.base_pack, "news", "images")
    ev_actions = {}
    for a in w.actions:
        eid = a["event"].get("event_id")
        if eid: ev_actions.setdefault(eid, []).append(a)
    author = _author(w); n_story = n_hl = 0
    for m in moments:
        if m["type"] == "milestone":
            if m["importance"] < 2: continue
            kpi = m.get("kpi") or ""; d = m["date"]
            ms = [ym(x) for x in months(w.start, w.kpi_end)]; mo = ym(d)
            before = _val(w, kpi, ms[max(0, ms.index(mo) - 3)]) if mo in ms else None; after = _val(w, kpi, mo) if mo in ms else None
            dec = int(defs.get(kpi, {}).get("decimals") or 0)
            fn = f"{d.isoformat()}-{slug(m['title'])}.md"
            fm = [f"title: {m['title']}", f"date: {d.isoformat()}", f"element: {m['element'] or 9}", f"importance: {m['importance']}", f"site: {m['site'] if m['site'] != 'ACE' else 'ACE'}",
                  f"moment: {m['moment_id']}"] + ([f"kpi: {kpi}"] if kpi else []) + ([f"before: {_fmt(before, dec).replace(',', '')}", f"after: {_fmt(after, dec).replace(',', '')}"] if before is not None and after is not None else [])
            open(os.path.join(hdir, fn), "w", encoding="utf-8").write("---\n" + "\n".join(fm) + "\n---\n" + m["summary"] + "\n")
            m["story"] = f"highlights/{fn}"; n_hl += 1
            continue
        keep = m["importance"] >= 3 or m["source"] in ("plant", "scenario") or (m["type"] == "warning" and m["importance"] >= 2)
        if m["source"] == "event" and m["importance"] < 3: keep = False
        if not keep: continue
        title, stand, body = _story(w, m, defs, ev_actions)
        d = m["date"]; base = f"{d.isoformat()}-{slug(title)}"
        scene = SCENES.get(m["site"], "one-live.svg")
        if "drill" in title.lower(): scene = "emergency-drill.svg"
        if "inspection" in title.lower() or "pigging" in title.lower(): scene = "inspection-campaign.svg"
        if os.path.exists(os.path.join(scenes, scene)): shutil.copyfile(os.path.join(scenes, scene), os.path.join(ndir, "images", scene))
        chart = None
        if m.get("kpi"):
            svg = _chart_svg(w, m["kpi"], d, title, defs)
            if svg:
                chart = f"{base}-chart.svg"; open(os.path.join(ndir, "images", chart), "w", encoding="utf-8").write(svg)
        kws = sorted({m["type"], m["site"].lower()} | ({defs[m["kpi"]]["category"].lower()} if m.get("kpi") in defs else set()))
        links = [l.replace("RSK:", "RISK:") for l in m["links"] if l.split(":")[0] in ("KPI", "PRS", "CI", "DOC", "RSK", "EV")]
        fm = [f"title: {title}", f"standfirst: {stand}", f"date: {d.isoformat()}", f"importance: {m['importance']}", f"keywords: [{', '.join(kws)}]",
              f"site: {m['site']}", f"element: {m['element'] or 9}", f"links: [{', '.join(links)}]", f"image: {scene}",
              f"caption: {SITE_NAME.get(m['site'], m['site'])[:1].upper() + SITE_NAME.get(m['site'], m['site'])[1:]}.", f"author: {author}", f"moment: {m['moment_id']}"]
        text = "---\n" + "\n".join(fm) + "\n---\n" + "\n\n".join(body) + "\n"
        if chart: text += f"\n![{_e(defs.get(m['kpi'], {}).get('name', m['kpi']))}, month by month]({chart})\n"
        open(os.path.join(ndir, base + ".md"), "w", encoding="utf-8").write(text)
        m["story"] = f"news/{base}.md"; n_story += 1
    for d_, what in ((ndir, "news"), (hdir, "highlights")):
        open(os.path.join(d_, "README.md"), "w").write(f"# {what}/\n\nWritten by the ONE news writer (sim/engine/news.py) from this pack's timeline. Each file names its moment.\n")
    return n_story, n_hl
