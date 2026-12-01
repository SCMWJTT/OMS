"""Spec 7.1 Market and budget, 7.2 People (staff list fixed; needs shown as data)."""
from .util import clamp, poisson


# ------------------------------------------------------------------ 7.1 market and budget
def market_init(w):
    w.state["fin"] = {"ytd_actual": 0.0, "ytd_budget": 0.0, "year": None}


def market_month(w):
    f = w.state["fin"]
    if f["year"] != w.m.year: f.update(ytd_actual=0.0, ytd_budget=0.0, year=w.m.year)
    oil, gas, fx = w.mk("oil"), w.mk("gas"), w.mk("fx")
    budget = w.p("plan_opex_ttd_m") * w.p("opex_budget_factor")
    ratio = oil / w.p("budget_oil_price")
    over = (f["ytd_actual"] / f["ytd_budget"] - 1) if f["ytd_budget"] else 0.0
    pressure = clamp(w.p("k_price") * max(0.0, 1 - ratio) + w.p("k_overrun") * max(0.0, over) + w.p("pressure_add"), 0, 100)
    w.mstate.update(oil=oil, gas_price=gas, fx=fx, budget_ttd_m=budget, pressure=pressure)


# ------------------------------------------------------------------ 7.2 people
def people_init(w):
    w.state["ppl"] = {"competence": w.p("competence0"), "train": w.p("train0"), "fatigue": 10.0,
                      "fb_open": w.p("proc_fb0"), "dev_open": w.p("dev_open0")}


def people_start(w):
    """Absence and available hours before work is allocated."""
    hol = w.p("absence_holiday_add") if w.m.month in (8, 12) else 0.0
    absence = w.p("absence_share") + hol
    lost_roles = sum(e.get("people", 1) for e in w.active_events("role_absent"))
    n = len(w.people)
    normal_h = n * w.p("hours_month") * (1 - absence) - lost_roles * w.p("hours_month")
    maint_h = w.p("maint_inhouse_h") * (1 - absence) - sum(e.get("people", 1) * w.p("hours_month") for e in w.active_events("role_absent") if e.get("maintenance"))
    w.mstate.update(absence=absence, emp_normal_h=normal_h, maint_inhouse_h=max(0.0, maint_h), roles_absent=lost_roles)


def people_finish(w):
    """After work allocation: hours, overtime, staffing gap, training, competence, fatigue, uncovered critical roles."""
    r = w.rng("people"); s = w.state["ppl"]; ms = w.mstate
    ot = ms.get("overtime_h", 0.0)
    hrs_emp = ms["emp_normal_h"] + ot
    load = ms.get("load", 1.0)                       # demand ÷ normal capacity (maintenance pool)
    excess = max(0.0, load - 1.0)
    pressure = ms["pressure"]
    # training slips with workload and budget pressure, recovers slowly
    target = w.p("train0") - w.p("t_load") * excess * 100 - w.p("t_pressure") * pressure / 100 - (w.p("t_absence_k") if w.m.month in (8, 12) else 0)
    s["train"] += (target - s["train"]) * w.p("train_recovery") + r.gauss(0, 0.6)
    s["train"] = clamp(s["train"], 60, 99.5)
    # competence of safety-critical roles follows training with a lag
    s["competence"] += (s["train"] - w.p("comp_gap") - s["competence"]) * w.p("comp_follow") + r.gauss(0, 0.5)
    s["competence"] = clamp(s["competence"], 50, 99)
    # fatigue from overtime and campaigns
    ot_share = ot / max(1.0, ms["maint_inhouse_h"])
    s["fatigue"] = clamp(s["fatigue"] * (1 - w.p("fatigue_recovery")) + w.p("fatigue_k") * ot_share * 100 + ms.get("campaign_h", 0) / 1000, 0, 100)
    # critical roles with nobody available and no cover
    n_crit = int(w.p("critical_roles"))
    p_unc = w.p("uncover_p") * (1 + 2 * (ms["absence"] - w.p("absence_share"))) * (1 + excess)
    vac = sum(1 for _ in range(n_crit) if r.random() < p_unc) + ms["roles_absent"]
    gap_fte = ms.get("gap_h", 0.0) / w.p("fte_hours")
    hrs_con = (w.p("contract_base_h") * r.uniform(0.96, 1.04) + w.p("maint_contract_h") + ms.get("flex_h", 0.0)
               + ms.get("campaign_h", 0.0) + ms.get("ndt_h", 0.0))
    ms["hrs_con"] = hrs_con
    w.put("HRS-CON", "ACE", round(hrs_con))
    ms.update(competence=s["competence"], fatigue=s["fatigue"])
    w.put("HRS-EMP", "ACE", round(hrs_emp))
    w.put("STAFF-GAP", "ACE", round(gap_fte, 1))
    w.put("VAC-CRIT", "ACE", vac)
    w.put("TRAIN-COMP", "ACE", round(s["train"], 1))
    w.put("COMP-SCR", "ACE", round(clamp(s["competence"] + r.gauss(0, 0.8), 50, 99.5), 1))
