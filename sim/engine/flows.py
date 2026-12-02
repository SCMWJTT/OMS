"""Spec 7.5 for the processes mapped with a `drivers` block (all but MOC and Inspection, which have their own rules in processes.py).

Everything here is read from the model files:
  drivers.arrivals  where cases come from (rate, plan, events, maintenance hours, another process's outcome) and what makes them rise
  drivers.branches  which decision goes the bad way, and what drives it (rises_with / falls_with)
  drivers.waits     the reason a step waits, and what makes the wait longer
  drivers.outcomes  hand-offs: a finished step that starts a case in another process (probabilities in the parameter file, key handoff_p)
  sim_defaults      volume and the share of cases written to the ledger (ledger_sample) for busy processes
  due_days          when a case with no due date of its own should close
The state drivers are the same everywhere (spec 7.5): budget_pressure, workload, absence, low_competence, fatigue, culture,
asset_condition, control_health, weather, campaigns. Each is turned into an index: 0 = the baseline company, 1 = noticeably worse."""
import collections, datetime as dt, math, re
from .util import D, clamp, poisson, month_end, pick_w
from .processes import Proc, MOC, AIM

H = dt.timedelta(hours=1)
PREFIX = {"ACE-AIM-PRS-002": "ANO", "ACE-BPM-PRS-001": "PRC", "ACE-BPM-PRS-002": "PRV", "ACE-CON-PRS-001": "PQ", "ACE-COW-PRS-001": "PTW",
          "ACE-DOC-PRS-001": "DCR", "ACE-EMR-PRS-001": "DRL", "ACE-ENG-PRS-410": "SIF", "ACE-HMA-PRS-001": "CLS", "ACE-INC-PRS-001": "INV",
          "ACE-LOG-PRS-001": "TRQ", "ACE-MNT-PRS-001": "WO", "ACE-MNT-PRS-002": "DEV", "ACE-OPS-PRS-001": "LIM", "ACE-PRF-PRS-001": "AUD",
          "ACE-RSK-PRS-001": "RRV", "ACE-WEL-PRS-001": "WHO", "ACE-WEL-PRS-002": "ANN"}
# which recorded events start a case (spec 7.6 event types)
EVENT_TYPES = {"ACE-INC-PRS-001": None,  # every recorded event except audit findings and IOW excursions logged by the limit process
               "ACE-OPS-PRS-001": {"IOW excursion", "PSE Tier 3"},
               "ACE-WEL-PRS-002": {"Well integrity"},
               "ACE-WEL-PRS-001": set()}
SITES_OPS = {"PAP": 0.25, "CHB": 0.1, "SAP": 0.08, "CPF": 0.25, "LND": 0.2, "PLB": 0.05, "HOF": 0.07}
OFFICE = {"ACE-BPM-PRS-001", "ACE-BPM-PRS-002", "ACE-DOC-PRS-001", "ACE-PRF-PRS-001", "ACE-CON-PRS-001"}
HIGH_VOLUME = {"ACE-COW-PRS-001", "ACE-MNT-PRS-001", "ACE-LOG-PRS-001"}   # arrivals have their own rule; no hand-offs into them
DRIVER_WORDS = ["budget_pressure", "workload", "absence", "low_competence", "fatigue", "culture", "asset_condition", "control_health", "weather", "campaigns"]


def index(w, name, site=None):
    """0 = baseline company, 1 = noticeably worse (negative = better than baseline)."""
    ms = w.mstate
    if name == "budget_pressure": v = ms["pressure"] / 20
    elif name == "workload": v = (ms.get("load", 1.0) - 1.0) / 0.1
    elif name == "absence": v = (ms.get("absence", 0.07) - w.p("absence_share")) / 0.05
    elif name == "low_competence": v = (88 - ms.get("competence", 88)) / 5
    elif name == "fatigue": v = ms.get("fatigue", 10) / 20
    elif name == "culture": v = (w.p("culture_ref") - w.p("culture", site=site or "HOF")) / 10
    elif name == "asset_condition":
        c = ms["cond_site"].get(site, ms["cond_all"]) if site else ms["cond_all"]; v = (w.p("cond_ref") - c) / 5
    elif name == "control_health":
        h = ms["health_site"].get(site, ms["health_all"]) if site else ms["health_all"]; v = (w.p("health_ref") - h) / 5
    elif name == "weather": v = (1.0 if w.m.month in (6, 7, 8, 9, 10, 11) else 0.0) + sum(ms.get("weather_shut", {}).values())
    elif name == "campaigns": v = float(w.p("campaigns_on")) + (1.0 if w.active_events("campaign") else 0.0)
    else: v = 0.0
    return clamp(v, -2, 6)


def factor(w, rises=(), falls=(), site=None):
    k = w.p("driver_k")
    x = sum(index(w, d, site) for d in rises) - sum(index(w, d, site) for d in falls)
    return math.exp(k * x)


def words(texts):
    """State drivers named in free text such as 'rises as asset_condition falls'."""
    out = []
    for t in texts or []:
        for d in DRIVER_WORDS:
            if d in t and "rises" in t: out.append(d)
    return out


def init(w):
    st = {"procs": {}, "pending": collections.defaultdict(list), "seq": collections.Counter(), "arrivals": collections.Counter(),
          "kpi": collections.defaultdict(collections.Counter)}
    for pid, m in w.models.items():
        if pid in (MOC, AIM) or not m.get("drivers"): continue
        P = Proc(w, pid)
        P.sample = float(m.get("sim_defaults", {}).get("ledger_sample") or 1.0)            # share simulated in detail (the model's choice)
        P.write = float(w.p("ledger_sample", site=pid, default=P.sample))                 # share written to the ledger (site size)
        for lane in P.lanes.values(): lane.scale = P.sample
        st["procs"][pid] = P
    # hand-off table: every outcome in every model, with the probability from the parameter file (0 if not listed)
    edges = collections.defaultdict(list)
    for pid, m in w.models.items():
        for key, texts in ((m.get("drivers") or {}).get("outcomes") or {}).items():
            sid, _, label = key.partition(":")
            for t in texts:
                for tgt in re.findall(r"ACE-[A-Z]{3}-PRS-\d{3}", t):
                    p = w.p("handoff_p", site=f"{pid}:{sid}>{tgt}", default=0.0)
                    if p > 0 and tgt not in HIGH_VOLUME: edges[(pid, sid)].append(dict(label=label, target=tgt, p=p, text=t))
    st["edges"] = edges
    w.state["flows"] = st


def _site_for(w, r, pid, hint=None):
    if hint: return hint
    if pid in OFFICE: return "HOF"
    if pid == "ACE-HMA-PRS-001": return "CPF"
    if pid in ("ACE-WEL-PRS-001", "ACE-WEL-PRS-002"): return "LND" if r.random() < 0.7 else "PAP"
    return pick_w(r, SITES_OPS)


def handoff(w, src, sid, label, when, ctx):
    """A finished step in `src` may start a case in another process."""
    st = w.state["flows"]; r = w.rng("handoffs")
    for e in st["edges"].get((src, sid), []):
        if e["label"] and e["label"] != label: continue
        if r.random() >= e["p"]: continue
        t = e["target"]
        if t == MOC:
            w.state["moc_triggers"].append(dict(date=(when + dt.timedelta(days=r.randint(2, 20))).date(), site=ctx.get("site", "CPF"),
                                                 system=ctx.get("system", "OPS"), category="Process", title=f"Change following {ctx.get('title', src)[:80]}", risk_ids=""))
        elif t in st["procs"]:
            st["pending"][t].append(dict(when=when + dt.timedelta(hours=r.randint(4, 72)), site=ctx.get("site"), title=ctx.get("title", ""),
                                         ref=ctx.get("case_id_key", ""), src=f"{src}:{sid}"))


def _hooks(w, P):
    m = P.m; d = m.get("drivers") or {}; r = w.rng(f"flow-hooks:{P.pid}")
    br = d.get("branches") or {}; wt = d.get("waits") or {}

    def wait(case, s, t, lat):
        x = wt.get(s["id"])
        if not x: return None
        f = factor(w, x.get("rises_with", []), x.get("falls_with", []), case["site"])
        lat2 = lat * f
        return (lat2, x.get("reason", "information") if lat2 > 2 else "")

    def branch(case, s, brs):
        x = br.get(s["id"])
        if not x: return brs
        f = factor(w, x.get("rises_with", []), x.get("falls_with", []), case["site"])
        bad = [b for b in brs if b["label"] == x.get("label")]
        if not bad: return brs
        b0 = bad[0]; p_new = clamp(b0["p"] * f, 0.005, 0.95)
        rest = sum(b["p"] for b in brs if b is not b0) or 1.0
        return [dict(b, p=p_new) if b is b0 else dict(b, p=b["p"] * (1 - p_new) / rest) for b in brs]

    def after(case, s, when):
        label = case["rows"][-1]["branch"] if s["type"] == "xor" else ""
        if label: st_k = w.state["flows"]["kpi"][P.pid]; st_k[f"{s['id']}:{label}"] += 1
        handoff(w, P.pid, s["id"], label, when, case)
        return when

    def end(case, s, t):
        case["outcome"] = s["name"]

    def rework_reason(case, s):
        for b in s.get("branches", []):
            if b.get("loop") == "rework" and b.get("reason"): return b["reason"]
        return "incomplete"

    return dict(wait=wait, branch=branch, after=after, end=end, rework_reason=rework_reason)


def _arrivals(w, pid, P):
    """How many cases arrive this month (the full count; only a sample may be simulated)."""
    r = w.rng(f"arrivals:{pid}"); m = P.m; a = (m.get("drivers") or {}).get("arrivals") or {}
    src = a.get("source"); base = w.p("arrival_rate", site=pid, default=a.get("per_month", m["sim_defaults"]["volume_per_year"] / 12))
    rises = words(a.get("plus")) + (["campaigns"] if any("campaign" in t for t in a.get("plus", [])) else [])
    f = factor(w, rises)
    me = month_end(w.m); evs = []
    if src == "maintenance_hours":
        n = int(w.kpi[("PTW-ISSUED", "ACE")].get(w.m.strftime("%Y-%m"), base))
    elif src == "events":
        types = EVENT_TYPES.get(pid)
        evs = [e for e in w.events_rec if e["date"].year == w.m.year and e["date"].month == w.m.month and e["recorded"]
               and (e["type"] not in ("Audit finding",) if types is None else e["type"] in types)]
        n = poisson(r, base * f)            # the part not tied to a recorded event (limit proposals, readings, etc.)
    elif src == "asset_plan" and pid == "ACE-MNT-PRS-001":
        n = poisson(r, base * w.mstate.get("maint_done_h", 14000) / w.p("maint_ref_h"))
    elif src == "asset_plan":
        n = poisson(r, base)
    elif src == "process_outcome":
        n = poisson(r, base * f)            # the part not handed over by a simulated process this run
    else:
        n = poisson(r, base * f)
    return n, evs


def _linked(w, pid):
    """Cases handed over by MOC, Inspection and the events register (the processes with their own rules in processes.py)."""
    r = w.rng(f"linked:{pid}"); out = []
    inm = lambda d: d is not None and d.year == w.m.year and d.month == w.m.month
    if pid == "ACE-AIM-PRS-002":      # an inspection anomaly starts an anomaly case
        for c in w.state["aim"].cases:
            if c.get("outcome") == "Anomaly" and c.get("s11_at") and inm(c["s11_at"].date()):
                out.append(dict(when=c["s11_at"] + dt.timedelta(hours=r.randint(2, 48)), site=c["site"], title=f"{c['tag']} {c['technique']} finding", ref=c.get("asset_id", "")))
    if pid in ("ACE-ENG-PRS-410", "ACE-DOC-PRS-001"):   # closed MOCs that touch instrumented protection, or need document changes
        p = w.p("handoff_p", site=f"{MOC}:S11>{pid}", default=0.0)
        for c in w.state["moc"].cases:
            if c.get("closed") and inm(c["closed"].date()) and c.get("outcome") == "Closed" and r.random() < p:
                out.append(dict(when=c["closed"] + dt.timedelta(hours=r.randint(4, 96)), site=c["site"], title=c["title"], ref=""))
    evs = [e for e in w.events_rec if inm(e["date"])]
    if pid == "ACE-MNT-PRS-002":      # an SCE test failure needs a deviation until it is restored
        for e in evs:
            if e["type"] == "SCE test failure":
                out.append(dict(when=dt.datetime.combine(e["date"], dt.time(10)), site=e["site"], title=e["title"], ref=""))
    if pid == "ACE-RSK-PRS-001":      # a control that failed on demand triggers a risk review
        for e in evs:
            if e.get("controls_failed"):
                out.append(dict(when=dt.datetime.combine(e["date"], dt.time(10)) + dt.timedelta(days=r.randint(3, 20)), site=e["site"], title=f"Review after: {e['title'][:70]}", ref=e.get("risk_ids", "")))
    if pid in ("ACE-PRF-PRS-001", "ACE-EMR-PRS-001"):   # a serious event brings an extra audit or drill
        p = w.p("handoff_p", site=f"events>{pid}", default=0.0)
        for e in evs:
            if e["type"] in ("PSE Tier 1", "PSE Tier 2", "Lost time injury") and r.random() < p:
                out.append(dict(when=dt.datetime.combine(e["date"], dt.time(10)) + dt.timedelta(days=r.randint(10, 40)), site=e["site"], title=f"After {e['type']}: {e['title'][:60]}", ref=""))
    return out


def month(w):
    """Run every drivered process for this month: arrivals, flow, ledgers and the KPIs that come from them."""
    st = w.state["flows"]; me = month_end(w.m)
    t_end = min(dt.datetime.combine(me, dt.time()), dt.datetime.combine(w.end, dt.time())) + dt.timedelta(days=1)
    for pid, P in st["procs"].items():
        r = w.rng(f"flow:{pid}")
        n, evs = _arrivals(w, pid, P)
        items = []
        for e in evs:
            items.append(dict(when=dt.datetime.combine(e["date"], dt.time(9)) + dt.timedelta(minutes=r.randint(0, 480)), site=e["site"],
                              title=e["title"], cls=e.get("severity", ""), ref_event=e))
        for _ in range(n):
            day = w.m + dt.timedelta(days=r.randint(0, me.day - 1))
            items.append(dict(when=dt.datetime.combine(day, dt.time(7)) + dt.timedelta(minutes=r.randint(0, 600)), site=None, title=""))
        pend = st["pending"].pop(pid, [])
        items += [x for x in pend if x["when"] < t_end] + _linked(w, pid)
        st["pending"][pid] = [x for x in pend if x["when"] >= t_end]
        st["arrivals"][(pid, w.m.strftime("%Y-%m"))] = len(items)
        label = P.m.get("case_label", "case")
        for it in sorted(items, key=lambda x: x["when"]):
            y = it["when"].year; st["seq"][(pid, y)] += 1; k = st["seq"][(pid, y)]
            if P.sample < 1 and r.random() >= P.sample: continue      # counted, not simulated in detail
            site = _site_for(w, r, pid, it.get("site"))
            title = it.get("title") or f"{label[:1].upper()}{label[1:]} at {site}"
            if it.get("src"): title = f"{label[:1].upper()}{label[1:]}: {it['title'][:90]}" if it.get("title") else title
            due = (it["when"] + dt.timedelta(days=int(P.m.get("due_days") or 30))).date()
            case = dict(pid=pid, site=site, title=title, ref=it.get("ref", ""), cls=it.get("cls", ""), due=due, revision=P.m.get("revision", "01"),
                        seqno=k, year=y, ref_event=it.get("ref_event"))
            P.open(case, it["when"])
        P.run_until(t_end, _hooks(w, P))
    _kpis(w)


def _kpis(w):
    """Company measures that come from the process records, so the dashboards and the process pages tell the same story."""
    st = w.state["flows"]; me = month_end(w.m); key = w.m.strftime("%Y-%m"); r = w.rng("flow-kpis")
    P = st["procs"].get("ACE-EMR-PRS-001")
    if P:
        due = [c for c in P.cases if c["due"].year == w.m.year and c["due"].month == w.m.month]
        if due: w.put("DRILLS", "ACE", round(100 * sum(1 for c in due if c["closed"] and c["closed"].date() <= c["due"]) / len(due)))
    P = st["procs"].get("ACE-RSK-PRS-001")
    if P:
        w.put("RISK-REVIEW", "ACE", sum(1 for c in P.cases if c["opened"].date() <= me and c["due"] < me and (not c["closed"] or c["closed"].date() > me)))
    P = st["procs"].get("ACE-COW-PRS-001")
    if P:
        k = st["kpi"]["ACE-COW-PRS-001"]
        nr = sum(v for kk, v in k.items() if "Not ready" in kk or "Sample" in kk or "Non-conform" in kk)
        k.clear()
        w.put("PTW-NC", "ACE", int(round(nr / max(P.sample, 0.01) * w.p("ptw_nc_share"))))
