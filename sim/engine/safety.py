"""Spec 7.6 Events and safety, actions (7.9), and the reporting filter for events (section 8).
Event wording, owners and risk links are drawn from pools learned from the reference pack, so the records read like ACE's."""
import collections, datetime as dt, math
from .util import D, clamp, poisson, tri, month_end, pick_w
from . import controls

PERSONAL = ["Near miss", "First aid", "Medical treatment", "Restricted work", "Lost time injury", "Vehicle incident"]
PROCESS = ["PSE Tier 3", "PSE Tier 2", "Spill", "Environmental exceedance"]
OTHER = ["Security"]
RECORDABLE = {"Medical treatment", "Restricted work", "Lost time injury"}
SITES = ["PAP", "CHB", "SAP", "CPF", "LND", "PLB", "HOF"]


def init(w):
    ev = w.reg("INC-REG-001_events"); acts = w.reg("INC-REG-001_actions")
    pools = dict(title=collections.defaultdict(list), title_t=collections.defaultdict(list), sev=collections.defaultdict(collections.Counter),
                 risk=collections.defaultdict(collections.Counter), proc=collections.defaultdict(collections.Counter),
                 share=collections.defaultdict(collections.Counter), act_title=collections.defaultdict(list), act_owner=collections.defaultdict(list),
                 act_rate=collections.Counter(), n_type=collections.Counter())
    by_id = {}
    for e in ev:
        if e.get("notes"): continue  # storyline records are not used as templates
        t, s = e["type"], e["site"]
        pools["title"][(t, s)].append(e["title"]); pools["title_t"][t].append(e["title"])
        pools["sev"][t][e["severity"]] += 1; pools["share"][t][s] += 1; pools["n_type"][t] += 1
        pools["risk"][(t, s)][e["risk_ids"]] += 1; pools["proc"][t][e["processes"]] += 1
        by_id[e["event_id"]] = e
    for a in acts:
        e = by_id.get(a["event_id"])
        if not e: continue
        pools["act_title"][e["type"]].append(a["title"]); pools["act_owner"][e["site"]].append(a["owner"]); pools["act_rate"][e["type"]] += 1
    w.state["safety"] = {"pools": pools, "rec12": collections.deque(maxlen=12), "hrs12": collections.deque(maxlen=12)}


def _mode(counter, default="1"):
    return counter.most_common(1)[0][0] if counter else default


def add_event(w, date, site, typ, title=None, severity=None, risk_ids=None, pse="", spill="", controls_failed="", controls_tested="",
              processes=None, note="", asset=None, sce=None, downtime=0.0, actions=None, plant=None, recorded=True, moc=None):
    """Create one true event (and its recorded copy unless the reporting layer drops it)."""
    r = w.rng("events"); P = w.state["safety"]["pools"]
    if title is None:
        pool = P["title"].get((typ, site)) or P["title_t"].get(typ) or [typ]
        title = r.choice(pool)
        if asset is not None and typ == "SCE test failure": title = f"{asset['tag']} {asset['title']}: performance test failed"
    if severity is None: severity = _mode(P["sev"].get(typ, collections.Counter()), "1")
    if risk_ids is None:
        rc = P["risk"].get((typ, site))
        risk_ids = pick_w(r, rc) if rc and r.random() < 0.85 else ""
    if processes is None:
        pc = P["proc"].get(typ); processes = _mode(pc, "") if pc else ""
    if typ == "Spill" and spill == "": spill = round(tri(r, (0.1, 0.6, 4.5)), 1)
    if typ in ("PSE Tier 2", "PSE Tier 1") and not controls_failed and risk_ids:
        cs = sorted([c for c in w.state["ctl"]["list"] if c.get("risk_id") == risk_ids.split(";")[0].strip() and c["eff"] and c["eff"] <= date], key=lambda c: c["h"])
        controls_failed = "; ".join(c["control_id"] for c in cs[:1 if typ == "PSE Tier 2" else 2])
    e = dict(date=date, site=site, type=typ, title=title, severity=str(severity), pse_tier=pse or {"PSE Tier 3": "3", "PSE Tier 2": "2", "PSE Tier 1": "1"}.get(typ, ""),
             spill_bbl=spill, risk_ids=risk_ids, controls_tested=controls_tested, controls_failed=controls_failed, processes=processes, notes=note,
             downtime=downtime, recorded=recorded, actions_spec=actions, plant=plant)
    w.events_true.append(e)
    if recorded:
        w.events_rec.append(e)
        for cid in [x.strip() for x in controls_failed.split(";") if x.strip()]:
            controls.hit(w, cid, date, e, f"Failed on demand: {title[:60]}")
        for rid in [x.strip() for x in (risk_ids or "").split(";") if x.strip()]:
            if typ in ("PSE Tier 2", "PSE Tier 1", "Lost time injury") or (plant and plant.get("rerate")): controls.flag_risk(w, rid, date)
        _make_actions(w, e)
        trig_p = {"PSE Tier 1": 0.9, "PSE Tier 2": 0.6, "Lost time injury": 0.3, "SCE test failure": 0.12, "Environmental exceedance": 0.15}.get(typ, 0)
        if moc or (trig_p and r.random() < trig_p):
            mc = moc or {}
            w.state["moc_triggers"].append(dict(date=mc.get("date") and D(mc["date"]) or date + dt.timedelta(days=r.randint(3, 20)), site=site,
                                                 system=mc.get("system", "OPS"), category=mc.get("category", "Process"),
                                                 title=mc.get("title", f"Change following event: {title[:70]}"), risk_ids=risk_ids, event=e, cls=mc.get("cls"),
                                                 storyline=mc.get("storyline", ""), plant_ref=plant,
                                                 **{k: mc[k] for k in ("documents", "controls") if k in mc}))
    if downtime: w.mstate.setdefault("event_downtime", collections.defaultdict(float))[site] += downtime
    return e


def _make_actions(w, e):
    r = w.rng("actions"); P = w.state["safety"]["pools"]
    if e.get("actions_spec") is not None:
        for a in e["actions_spec"]:
            w.actions.append(dict(event=e, title=a["title"], owner=w.who(a["owner"]) if "—" not in a["owner"] else a["owner"],
                                  due=D(a["due"]), closed=D(a["closed"]) if a.get("closed") else None, result=a.get("result", ""), fixed=True))
        return
    n_t = P["n_type"].get(e["type"], 0)
    rate = P["act_rate"].get(e["type"], 0) / n_t if n_t else (1.0 if e["type"] in ("PSE Tier 1", "Spill") else 0.0)
    n = poisson(r, rate) if rate < 1 else max(1, poisson(r, rate))
    for _ in range(n):
        titles = P["act_title"].get(e["type"]) or ["Investigate and close out the event"]
        owners = P["act_owner"].get(e["site"]) or P["act_owner"].get("HOF") or ["Christina Bain — HSE Manager"]
        days = {"1": 30, "2": 45, "3": 60, "4": 60}.get(e["severity"], 45)
        w.actions.append(dict(event=e, title=r.choice(titles), owner=r.choice(owners), due=e["date"] + dt.timedelta(days=days), closed=None, result="", fixed=False))


def month(w):
    """Draw this month's events for every site from rates and the multipliers of spec 7.6."""
    r = w.rng("events-draw"); st = w.state["safety"]; P = st["pools"]; ms = w.mstate
    me = month_end(w.m)
    hrs = (w.kpi[("HRS-EMP", "ACE")].get(w.m.strftime("%Y-%m"), 50000) or 50000) + ms.get("hrs_con", 64000)
    M_act = hrs / w.p("exposure_ref")
    comp, fat = ms.get("competence", 88), ms.get("fatigue", 10)
    for typ in PERSONAL + PROCESS + OTHER:
        lam_co = w.p("ev_rate", site=typ)
        shares = P["share"].get(typ) or collections.Counter({"CPF": 1})
        tot = sum(shares.values())
        for site in SITES:
            sh = shares.get(site, 0) / tot
            if sh <= 0: continue
            h = ms["health_site"].get(site, ms["health_all"]); c = ms["cond_site"].get(site, ms["cond_all"])
            M_ctrl = clamp(1 + w.p("m_ctrl") * (w.p("health_ref") - h) / 100, 0.4, 4)
            M_cond = math.exp(w.p("m_cond") * ((100 - c) - (100 - w.p("cond_ref"))) / 100)
            if typ in PERSONAL:
                lam = lam_co * sh * M_act * (1 + w.p("m_comp") * (88 - comp) / 100) * (1 + w.p("m_fat") * fat / 100) * math.sqrt(M_ctrl)
                if typ in RECORDABLE: lam *= M_ctrl
            elif typ in PROCESS:
                lam = lam_co * sh * M_cond * M_ctrl
            else:
                lam = lam_co * sh
            for _ in range(poisson(r, lam)):
                day = w.m + dt.timedelta(days=r.randint(0, me.day - 1))
                rec = True
                if typ == "Near miss": rec = r.random() < clamp(w.p("report_share") * w.p("culture", site=site) / w.p("culture_ref"), 0.15, 1)
                if typ == "First aid": rec = r.random() < clamp(w.p("fa_report_share") * w.p("culture", site=site) / w.p("culture_ref"), 0.3, 1)
                down = tri(r, (0.3, 0.8, 2.5)) if (typ == "PSE Tier 2" and site in ("CPF", "PAP")) else 0.0
                add_event(w, day, site, typ, recorded=rec, downtime=down)
        # Tier 1: barriers fail together
    for site in ("PAP", "CPF", "LND"):
        h = ms["health_site"].get(site, ms["health_all"]); c = ms["cond_site"].get(site, ms["cond_all"])
        lam = w.p("t1_base") * math.exp(2 * w.p("m_cond") * ((100 - c) - (100 - w.p("cond_ref"))) / 100) * clamp(1 + w.p("m_ctrl") * (w.p("health_ref") - h) / 100, 0.4, 4) ** 2
        for _ in range(poisson(r, lam)):
            add_event(w, w.m + dt.timedelta(days=r.randint(0, me.day - 1)), site, "PSE Tier 1", title="Loss of primary containment above Tier 1 threshold",
                      severity="4", spill=round(tri(r, (5, 20, 80)), 1), downtime=tri(r, (4, 10, 21)))
    for _ in range(poisson(r, w.p("iow_base"))):
        add_event(w, w.m + dt.timedelta(days=r.randint(0, me.day - 1)), "CPF", "IOW excursion", title="Process variable outside its integrity operating window", severity="2")


def plants_month(w):
    """Storyline beats from the scenario (always disclosed in the answer key)."""
    for pl in w.plants_in():
        if pl["plant"] != "event": continue
        e = add_event(w, D(pl["date"]), pl["site"], pl["type"], title=pl.get("title"), severity=pl.get("severity"), risk_ids=pl.get("risk_ids", ""),
                      spill=pl.get("spill_bbl", ""), controls_failed=pl.get("controls_failed", ""), controls_tested=pl.get("controls_tested", ""),
                      processes=pl.get("processes", ""), note=pl.get("note", ""), downtime=pl.get("downtime_days", 0), actions=pl.get("actions"), plant=pl,
                      moc=pl.get("moc"))
        pl["_event"] = e
        w.plant(pl["date"], "event", f"{pl['type']} at {pl['site']}: {pl.get('title', '')}", pl.get("should_cause", ""), pl.get("view", "Events and actions"),
                pl.get("expected_by", ""), ref=e)


def month_end_figures(w):
    """Actions closing, KPI counts by site, TRIR."""
    r = w.rng("actions-close"); ms = w.mstate; me = month_end(w.m)
    load = max(0.0, ms.get("load", 1) - 1)
    for a in w.actions:
        if a["fixed"] or a["closed"] or a["event"]["date"] > me: continue
        p = w.p("act_close") * (1 - w.p("act_load_penalty") * load) * w.p("culture", site="HOF") / w.p("culture_ref")
        if r.random() < clamp(p, 0.05, 0.95):
            lo = max(a["event"]["date"], w.m)
            a["closed"] = lo + dt.timedelta(days=r.randint(0, max(0, (me - lo).days)))
    live = [a for a in w.actions if a["event"]["date"] <= me and (not a["closed"] or a["closed"] > me)]
    w.put("ACT-OPEN", "ACE", len(live))
    w.put("ACT-OVERDUE", "ACE", sum(1 for a in live if a["due"] < me))
    # counts by site
    this = [e for e in w.events_true if e["date"].year == w.m.year and e["date"].month == w.m.month]
    rec = 0
    for site in SITES:
        es_t = [e for e in this if e["site"] == site]; es = [e for e in es_t if e["recorded"]]
        cnt = collections.Counter(e["type"] for e in es); cnt_t = collections.Counter(e["type"] for e in es_t)
        w.put("NEAR-MISS", site, cnt["Near miss"], true=cnt_t["Near miss"])
        w.put("FAC", site, cnt["First aid"], true=cnt_t["First aid"])
        w.put("MTC", site, cnt["Medical treatment"]); w.put("RWC", site, cnt["Restricted work"]); w.put("LTI", site, cnt["Lost time injury"])
        w.put("PSE-T1", site, sum(1 for e in es if e["pse_tier"] == "1")); w.put("PSE-T2", site, sum(1 for e in es if e["pse_tier"] == "2"))
        w.put("PSE-T3", site, sum(1 for e in es if e["pse_tier"] == "3"))
        sp = [e for e in es if e["spill_bbl"] != ""]
        w.put("SPILL-N", site, len(sp)); w.put("SPILL-BBL", site, round(sum(float(e["spill_bbl"]) for e in sp), 1))
        rec += sum(cnt[t] for t in RECORDABLE)
    st = w.state["safety"]
    st["rec12"].append(rec); st["hrs12"].append((w.kpi[("HRS-EMP", "ACE")].get(w.m.strftime("%Y-%m"), 50000)) + ms.get("hrs_con", 64000))
    w.put("TRIR", "ACE", round(sum(st["rec12"]) * 200000 / sum(st["hrs12"]), 2))
    w.put("STOP-WORK", "ACE", poisson(r, w.p("stop_work_base") * w.p("culture", site="HOF") / w.p("culture_ref") * (hrs_ratio(w))))
    ms["events_month"] = this


def hrs_ratio(w):
    return ((w.kpi[("HRS-EMP", "ACE")].get(w.m.strftime("%Y-%m"), 50000)) + w.mstate.get("hrs_con", 64000)) / w.p("exposure_ref")
