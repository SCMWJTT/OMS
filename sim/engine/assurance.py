"""Spec 7.9 Assurance, actions and documents, and the remaining company measures."""
import collections, datetime as dt, os
from .util import D, clamp, poisson, read_csv, month_end
from . import safety


def init(w):
    # the assurance plan is a company decision: audit dates, sites and names from the reference pack
    plan = collections.OrderedDict(); finds = []
    for e in w.reg("INC-REG-001_events"):
        if e["type"] == "Audit finding" and ":" in e["title"]:
            name, f = e["title"].split(":", 1)
            k = (e["date"][:7], e["site"], name.strip())
            plan.setdefault(k, e["date"]); finds.append(f.strip())
    w.state["audits"] = [dict(date=D(d), site=k[1], name=k[2]) for k, d in plan.items()]
    w.state["find_pool"] = sorted(set(finds)) or ["Record incomplete"]
    docs = read_csv(os.path.join(w.base_pack, "kpi", "history", "DOCS-ONE.csv"))
    w.state["docs_one"] = {r["month"]: float(r["value"]) for r in docs if r["site"] == "ACE"}
    tg = read_csv(os.path.join(w.base_pack, "kpi", "targets.csv"))
    w.state["targets"] = tg
    w.state["assur"] = {"fb": w.p("proc_fb0"), "grv": 82.0}


def month(w):
    r = w.rng("assurance"); ms = w.mstate; me = month_end(w.m); key = w.m.strftime("%Y-%m")
    load = max(0.0, ms.get("load", 1) - 1); pressure = ms["pressure"]; cult = w.p("culture", site="HOF") / w.p("culture_ref")
    # ---- audits: findings depend on the true gaps the audit samples
    nfind = 0
    for a in w.state["audits"]:
        if a["date"].year == w.m.year and a["date"].month == w.m.month:
            h = ms["health_site"].get(a["site"], ms["health_all"])
            gap = 1 + (w.p("health_ref") - h) / 20 + max(0.0, ms.get("backlog_wk", 4) - 4) * 0.15 + ms.get("docs_overdue", 50) / 200
            n = max(1, poisson(r, w.p("audit_find_base") * max(0.3, gap) * w.p("audit_thoroughness")))
            for i in range(n):
                f = r.choice(w.state["find_pool"])
                safety.add_event(w, a["date"] + dt.timedelta(days=i % 3), a["site"], "Audit finding", title=f"{a['name']}: {f}", severity="2",
                                 risk_ids="R-HOF-10", processes="ACE-PRF-PRS-001")
            nfind += n
    w.put("AUDIT-FIND", "ACE", nfind)
    w.put("AUDIT-PLAN", "ACE", round(clamp(w.p("audit_plan_base") - 25 * load - 6 * pressure / 100 + r.gauss(0, 4), 40, 100)))
    # audit actions closed on time (last 6 months of audit actions that fell due)
    six = me - dt.timedelta(days=183)
    due = [a for a in w.actions if a["event"]["type"] == "Audit finding" and six <= a["due"] <= me]
    ontime = [a for a in due if a["closed"] and a["closed"] <= a["due"]]
    w.put("AUDIT-ACT", "ACE", round(100 * len(ontime) / len(due)) if len(due) >= 3 else round(clamp(72 + r.gauss(0, 6), 40, 100)))
    # ---- documents (ONE publication is a framework fact; overdue reviews depend on owners' workload)
    one = w.state["docs_one"].get(key, 0.0)
    w.put("DOCS-ONE", "ACE", int(one))
    od = clamp(w.p("legacy_overdue") * (1 - one / 78) * (1 + 0.6 * load) + r.gauss(0, 2.5), 5, 95)
    ms["docs_overdue"] = od
    w.put("DOCS-OVERDUE", "ACE", round(od, 1))
    w.put("PROC-CURRENT", "ACE", round(clamp(97 - 0.27 * od - 20 * load + r.gauss(0, 1.5), 50, 100), 1))
    s = w.state["assur"]
    s["fb"] = max(0.0, s["fb"] + poisson(r, w.p("proc_fb_in")) - poisson(r, w.p("proc_fb_out") * (1 - 0.8 * load)))
    w.put("PROC-FB", "ACE", int(round(s["fb"])))
    w.put("DRILLS", "ACE", round(clamp(w.p("drills_base") - 30 * load - 8 * pressure / 100 + r.gauss(0, 5), 40, 100)))
    w.put("LEAD-VISITS", "ACE", poisson(r, w.p("lead_visits_base") * cult * (1 - pressure / 250)))
    s["grv"] = clamp(s["grv"] + (w.p("griev_base") - 15 * load - s["grv"]) * 0.5 + r.gauss(0, 7), 30, 100)
    w.put("GRIEV-CLOSE", "ACE", round(s["grv"]))
    w.put("RISK-REVIEW", "ACE", poisson(r, w.p("risk_review_base") + 0.25 * ms.get("risks_high", 8) * (1 + load * 3)))


def objectives(w):
    """Share of objective-linked KPI targets for this year that are on track on the year to date (run last, after all KPIs are in).
    '= 0' targets hold while the year-to-date total is zero; other '=' targets (a level to reach) hold once the latest value reaches it;
    '≥ / ≤ / <' targets compare the year-to-date average. Site-level KPIs are summed over sites."""
    key = w.m.strftime("%Y-%m"); on = tot = 0
    for t in w.state["targets"]:
        if t["year"] != str(w.m.year) or t.get("site", "ACE") not in ("ACE", "") or not t.get("objective_id") or not t.get("value"): continue
        try: tv = float(t["value"])
        except ValueError: continue
        by = {}
        for (k, site), ser in w.kpi.items():
            if k != t["kpi_id"]: continue
            if site == "ACE" or ("ACE" not in w.kpi_sites.get(k, ["ACE"])):
                for mo, v in ser.items():
                    if mo[:4] == key[:4] and mo <= key and v is not None: by[mo] = by.get(mo, 0) + v
        if not by: continue
        vals = [by[m] for m in sorted(by)]; op = t.get("operator", "")
        if op == "=" and tv == 0: ok = sum(vals) == 0
        elif op == "=": ok = vals[-1] >= tv
        elif op in ("≥", ">"): ok = sum(vals) / len(vals) >= tv
        elif op in ("≤", "<"): ok = sum(vals) / len(vals) <= tv
        else: continue
        tot += 1; on += 1 if ok else 0
    w.put("OBJ-TRACK", "ACE", round(100 * on / tot) if tot else 70)
