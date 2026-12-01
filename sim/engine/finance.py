"""Spec 7.10 Finance. Each cost is held in the currency it is incurred in (TT$ local, US$ for US$-priced items);
US$ is converted at the month's rate from the market schedule. Operating cost is reported in TT$ million, lifting cost in US$ per boe."""
from .util import month_end

GRADE_RATE = {"L1": "RATE_L1", "L2": "RATE_L2", "L3": "RATE_L3", "L4": "RATE_L4", "L5": "RATE_L5", "L6": "RATE_L6", "L7": "RATE_L7"}


def init(w):
    val = {r["key"]: float(r["value"]) for r in w.reg("BPM-VAL-001") if r["value"]}
    w.state["val"] = val
    # staff cost per hour, TT$: loaded US$ rate by grade (BPM-VAL-001) converted at the planning rate, as salaries are paid in TT$
    tt = 0.0
    for p in w.people:
        g = (p.get("Grade") or "L6")[:2]
        tt += val.get(GRADE_RATE.get(g, "RATE_L6"), 21) * w.p("fx_plan")
    w.state["fin"]["staff_tt_per_h_all"] = tt / max(1, len(w.people))
    w.state["fin_rows"] = []


def month(w):
    ms = w.mstate; f = w.state["fin"]; v = w.state["val"]; fx = ms["fx"]; days = month_end(w.m).day
    emp_h = w.kpi[("HRS-EMP", "ACE")][w.m.strftime("%Y-%m")]; ot = ms.get("overtime_h", 0.0)
    rows = []
    def add(cat, cur, amt):
        rows.append(dict(month=w.m.strftime("%Y-%m"), category=cat, currency=cur, amount=round(amt, 0), amount_ttd_m=round((amt * (fx if cur == "USD" else 1)) / 1e6, 3)))
    add("Staff", "TTD", f["staff_tt_per_h_all"] * (emp_h + 0.5 * ot) * w.p("staff_cost_k"))
    local_c = ms["hrs_con"] - ms.get("ndt_h", 0)
    add("Contractors (local)", "TTD", local_c * w.p("contract_rate_ttd"))
    add("Contractors (international specialists)", "USD", ms.get("ndt_h", 0) * v.get("RATE_CONTR", 85))
    add("Logistics: helicopters", "USD", ms["heli"] * v.get("HELI_TRIP_H", 1.2) * v.get("HELI_HOUR", 6500))
    add("Logistics: vessels", "USD", ms["boats"] * w.p("boat_days_per_trip") * v.get("BOAT_DAY", 14000) + days * v.get("PSV_DAY", 20000) * w.p("psv_share"))
    add("Maintenance materials (imported)", "USD", ms["maint_done_h"] * w.p("materials_usd_per_h"))
    oil_bbl = ms["oil_bbl_d"] * days; gas = ms["gas_mmscfd"] * days
    add("Chemicals and consumables", "USD", oil_bbl * w.p("chem_usd_bbl") + gas * w.p("chem_usd_mmscf"))
    inc = 0.0
    for e in ms.get("events_month", []):
        inc += {"PSE Tier 1": w.p("cost_t1"), "PSE Tier 2": w.p("cost_t2"), "Lost time injury": w.p("cost_lti"), "SCE test failure": w.p("cost_sce_fail")}.get(e["type"], 0)
        if e["spill_bbl"] != "": inc += float(e["spill_bbl"]) * w.p("cost_spill_bbl")
    add("Incidents (repairs, clean-up, investigation)", "USD", inc)
    add("Fixed costs (offices, leases, insurance, IT)", "TTD", w.p("fixed_ttd_m") * 1e6)
    opex_tt = sum(x["amount_ttd_m"] for x in rows)
    oil_rev = oil_bbl * (ms["oil"] - w.p("oil_discount")); gas_rev = gas * w.p("heat_value") * ms["gas_price"]
    rows.append(dict(month=w.m.strftime("%Y-%m"), category="Revenue: crude", currency="USD", amount=round(oil_rev), amount_ttd_m=round(oil_rev * fx / 1e6, 3)))
    rows.append(dict(month=w.m.strftime("%Y-%m"), category="Revenue: gas", currency="USD", amount=round(gas_rev), amount_ttd_m=round(gas_rev * fx / 1e6, 3)))
    rows.append(dict(month=w.m.strftime("%Y-%m"), category="Operating budget", currency="TTD", amount=round(ms["budget_ttd_m"] * 1e6), amount_ttd_m=round(ms["budget_ttd_m"], 3)))
    w.state["fin_rows"].extend(rows)
    f["ytd_actual"] += opex_tt; f["ytd_budget"] += ms["budget_ttd_m"]
    boe = oil_bbl + gas * 1000 / 6
    w.put("OPEX", "ACE", round(opex_tt, 1))
    w.put("LIFT-COST", "ACE", round(opex_tt * 1e6 / fx / boe, 2))
    ms["opex_tt"] = opex_tt
