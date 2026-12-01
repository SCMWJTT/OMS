"""Spec 7.3 Work demand and the deferral decision, 7.4 Assets and integrity."""
import collections, datetime as dt, math
from .util import D, clamp, poisson, tri, month_end, ym

PROD_CRITICAL = {"Compressor", "Pump", "Pipeline", "Well", "Process unit", "Pressure vessel", "Vessel", "Generator", "Chemical injection"}


def init(w):
    r = w.rng("assets-init")
    assets = w.reg("AIM-REG-002")
    for a in assets:
        yr = int((a.get("in_service") or "2000")[:4])
        age = max(0, 2024 - yr)
        a["cond"] = clamp(w.p("cond0") - 0.25 * age + r.gauss(0, 5), 45, 98)
    sces = w.reg("AIM-REG-001")
    for s in sces:
        s["interval_m"] = int((s.get("test_interval") or "12 months").split()[0])
    by_id = {a["asset_id"]: a for a in assets}
    # inspection plan: which assets are inspected, how often and by what technique (company facts from the reference ledger)
    cases = w.reg("BPM-LOG-ACE-AIM-PRS-001_cases")
    seen = collections.defaultdict(list)
    for c in cases:
        if "2024-01" <= c["opened"][:7] <= "2026-10": seen[c["asset_id"]].append(c)
    plan = []
    for aid, cs in seen.items():
        if aid not in by_id: continue
        per_year = len(cs) / (34 / 12)
        interval_d = 365 / per_year
        techs = [c["technique"] for c in cs]
        phase = r.uniform(0, interval_d)
        d = D("2023-02-01") + dt.timedelta(days=phase)
        k = 0
        while d <= D("2027-03-01"):
            plan.append(dict(asset_id=aid, due=d, technique=techs[k % len(techs)], site=by_id[aid]["site"], tag=by_id[aid]["tag"], title=by_id[aid]["title"]))
            k += 1; d += dt.timedelta(days=interval_d * r.uniform(0.92, 1.08))
    plan.sort(key=lambda x: x["due"])
    w.state["assets"] = {"list": assets, "by_id": by_id, "by_tag": {a["tag"]: a for a in assets}, "sces": sces,
                         "backlog": w.p("backlog0"), "overdue": 0.0, "insp_plan": plan, "cm_next": 0.0}


def month(w):
    """Allocate maintenance work against capacity, update condition, draw failures."""
    r = w.rng("assets"); st = w.state["assets"]; ms = w.mstate
    pressure = ms["pressure"]
    # ---- demand (hours)
    pm_h = w.p("pm_hours") * (1 + w.p("pm_growth") * ((w.m.year - 2024) + w.m.month / 12))
    n_sce = max(40, int(round(r.gauss(w.p("sce_plan_base"), 3.5))))
    sce_h = n_sce * w.p("sce_item_h")
    cm_in = w.p("cm_base_h") * r.uniform(0.9, 1.1) + st["cm_next"]; st["cm_next"] = 0.0
    camp_h = sum(e.get("hours", 0) for e in w.active_events("campaign"))
    cm_sched = st["backlog"] * w.p("cm_clear")
    demand = pm_h + sce_h + cm_sched
    # ---- capacity
    inhouse = ms["maint_inhouse_h"]; base_c = w.p("maint_contract_h")
    normal = inhouse + base_c
    over = max(0.0, demand - normal)
    ot = min(over, w.p("ot_cap") * inhouse); over -= ot
    flex_cap = w.p("flex_contract_h") * max(0.0, 1 - w.p("d_flex") * pressure / 100) * w.p("contractor_budget_factor")
    flex = min(over, flex_cap); over -= flex
    short = over; short_share = short / demand if demand else 0.0
    dp = 1 + w.p("d_pressure") * pressure / 100
    pm_frac = clamp(1 - w.p("pm_miss_base") * dp - short_share * w.p("w_pm") * dp + r.gauss(0, 0.012), 0.35, 1.0)
    sce_frac = clamp(1 - w.p("sce_miss_base") * dp - short_share * w.p("w_sce") * dp + r.gauss(0, 0.006), 0.5, 1.0)
    cm_done = cm_sched * clamp(1 - short_share * w.p("w_cm"), 0.2, 1.0)
    # ---- SCE work and tests
    done = int(round(n_sce * sce_frac)); missed = n_sce - done
    st["overdue"] = st["overdue"] * (1 - w.p("overdue_clear")) + missed
    fails = 0; sce_assets = [s for s in st["sces"]]
    weights = [12 / s["interval_m"] for s in sce_assets]
    tested = set()
    for _ in range(done):
        s = r.choices(sce_assets, weights=weights)[0]; tested.add(s["sce_id"])
        a = st["by_id"].get(s["asset_ids"].split(";")[0].strip())
        cond = a["cond"] if a else 75
        if r.random() < w.p("sce_fail_base") * math.exp(w.p("f_slope") * (100 - cond) / 100):
            fails += 1
            from .safety import add_event
            add_event(w, w.m + dt.timedelta(days=r.randint(0, 27)), s["site"], "SCE test failure", asset=a, sce=s)
            cm_in += tri(r, (10, 30, 90))
            if a: a["cond"] = min(100, a["cond"] + w.p("fail_repair_gain"))
    me = month_end(w.m)
    for s in st["sces"]:
        if s["sce_id"] in tested:
            s["last_test"] = (w.m + dt.timedelta(days=r.randint(0, 27))).isoformat()
            nd = D(s["last_test"]) + dt.timedelta(days=30 * s["interval_m"]); s["next_due"] = nd.isoformat()
    st["backlog"] = max(0.0, st["backlog"] + cm_in - cm_done)
    # ---- asset condition and in-service failures
    downtime = collections.defaultdict(float)
    for a in st["list"]:
        wear = w.p("wear", site=a["iso14224_class"], default=w.p("wear")) * w.p("wear_mult", site=a["site"]) * w.p("wear_mult_asset", site=a["tag"], default=1.0)
        frac = (pm_frac + sce_frac) / 2 if a.get("sce") == "Yes" else pm_frac
        wear *= 1 + w.p("wear_deferral_k") * (1 - frac)   # deferred maintenance compounds: missed work makes wear faster
        a["cond"] = clamp(a["cond"] - wear * r.uniform(0.7, 1.3) + frac * w.p("pm_r") * (100 - a["cond"]), 5, 100)
        crit = {"A": 1.0, "B": 0.6, "C": 0.35}.get(a.get("criticality", "B"), 0.6)
        if r.random() < w.p("fail_base") * crit * math.exp(w.p("f_slope") * (100 - a["cond"]) / 100):
            st["cm_next"] += tri(r, (20, 60, 220))
            if a.get("criticality") == "A" and a["iso14224_class"] in PROD_CRITICAL:
                downtime[a["site"]] += tri(r, (0.2, 0.8, 3.0))
                if r.random() < w.p("fail_pse3_p"):
                    from .safety import add_event
                    add_event(w, w.m + dt.timedelta(days=r.randint(0, 27)), a["site"] if a["site"] in ("CPF", "PAP", "LND") else "CPF", "PSE Tier 3", asset=a)
            a["cond"] = min(100, a["cond"] + w.p("fail_repair_gain"))
    cond_site = collections.defaultdict(list)
    for a in st["list"]: cond_site[a["site"]].append(a["cond"])
    ms["cond_site"] = {k: sum(v) / len(v) for k, v in cond_site.items()}
    ms["cond_all"] = sum(a["cond"] for a in st["list"]) / len(st["list"])
    ms["fail_downtime"] = downtime
    # ---- shared figures
    ms.update(pm_frac=pm_frac, sce_frac=sce_frac, overtime_h=ot, flex_h=flex, short_h=short, gap_h=flex + short,
              load=demand / normal if normal else 1.0, campaign_h=camp_h, maint_done_h=pm_h * pm_frac + sce_h * sce_frac + cm_done,
              backlog_wk=st["backlog"] / (normal / 4.33))
    w.put("SCE-PLAN", "ACE", n_sce)
    w.put("SCE-DONE", "ACE", round(100 * done / n_sce, 1))
    w.put("SCE-OVERDUE", "ACE", int(round(st["overdue"])))
    w.put("SCE-FAIL", "ACE", fails)
    w.put("PM-COMP", "ACE", round(100 * pm_frac, 1))
    w.put("BACKLOG-WK", "ACE", round(ms["backlog_wk"], 1))
    w.put("PTW-ISSUED", "ACE", int(round(w.p("ptw_base") + ms["maint_done_h"] / w.p("ptw_h_per_permit") + camp_h / 60 + r.gauss(0, 12))))
    ppl = w.state["ppl"]
    w.put("PTW-NC", "ACE", poisson(r, w.p("ptw_nc_base") * (1 + max(0, ms["load"] - 1) * 3) * w.p("culture_ref") / w.p("culture", site="HOF")))
    # deviations: unapproved deferrals and PM deferrals become deviations; a share closes each month
    infl = w.p("dev_in_base") + missed * 0.3 + max(0.0, 0.92 - pm_frac) * 20
    ppl["dev_open"] = max(0.0, ppl["dev_open"] * (1 - w.p("dev_close")) + poisson(r, infl))
    w.put("DEV-OPEN", "ACE", int(round(ppl["dev_open"])))


def site_cond(w, site):
    return w.mstate["cond_site"].get(site, w.mstate["cond_all"])
