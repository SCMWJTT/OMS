"""Spec 7.8 Production and environment (and logistics counts)."""
import collections, datetime as dt
from .util import D, clamp, poisson, tri, month_end

OIL_SITES = ["PAP", "CHB", "SAP", "LND"]


def init(w):
    w.state["prod"] = {}


def weather(w):
    """Weather shut-ins this month (scenario events), shared with the process module before cases move."""
    shut = collections.defaultdict(float)
    for e in w.active_events("weather_shutin"):
        for s in e.get("sites", ["PAP", "CHB", "SAP"]): shut[s] += e.get("days", 1)
    w.mstate["weather_shut"] = shut


def month(w):
    r = w.rng("production"); ms = w.mstate; me = month_end(w.m); days = me.day
    t = (w.m.year - 2024) + (w.m.month - 1) / 12
    ev_down = ms.get("event_downtime", {}); fail_down = ms.get("fail_downtime", {}); shut = ms.get("weather_shut", {})
    tot = 0; pot_tot = 0
    for s in OIL_SITES:
        base = w.p("prod_base", site=s) * (1 - w.p("decline", site=s)) ** t + w.p("prod_add", site=s)
        pot = base * r.uniform(0.975, 1.025)
        down = ev_down.get(s, 0) + fail_down.get(s, 0) + shut.get(s, 0)
        if s in ("CHB", "SAP"): down += ev_down.get("PAP", 0) + shut.get("PAP", 0) * 0  # tied back through Pommerac A
        act = pot * (1 - clamp(down / days, 0, 1)) * w.p("prod_factor", site=s)
        tot += round(act); pot_tot += pot
        w.put("PROD-OIL", s, round(act))
    w.put("PROD-OIL", "ACE", tot)
    routine = r.uniform(w.p("defer_routine_lo"), w.p("defer_routine_hi"))
    lost = max(0.0, pot_tot - tot) + routine
    w.put("DEFER-OIL", "ACE", round(lost))
    w.put("PROD-EFF", "ACE", round(100 * tot / (tot + lost), 1))
    gas_down = ev_down.get("CPF", 0) + fail_down.get("CPF", 0) + 0.5 * (ev_down.get("PAP", 0) + shut.get("PAP", 0))
    gas = w.p("gas_base") * (1 - w.p("gas_decline")) ** t * r.uniform(0.975, 1.02) * (1 - clamp(gas_down / days, 0, 1)) * w.p("gas_factor")
    w.put("PROD-GAS", "ACE", round(gas, 1))
    w.put("GAS-DCQ", "ACE", round(min(100.0, gas / w.p("gas_dcq") * 100 * r.uniform(0.99, 1.01)), 1))
    w.put("ALLOC-IMB", "ACE", round(r.uniform(0.15, 0.45) + w.p("alloc_add"), 2))
    cpf_trips = sum(1 for e in w.events_true if e["site"] == "CPF" and e["pse_tier"] in ("1", "2") and e["date"].year == w.m.year and e["date"].month == w.m.month)
    fl = r.uniform(38, 52) * w.p("flare_factor") + 6 * gas_down + 12 * cpf_trips
    w.put("FLARE", "ACE", round(fl, 1))
    w.put("GHG", "ACE", round(9800 * (tot + gas * 1000 / 6) / 13600 + fl * 62 + r.uniform(-250, 250)))
    sep = min(ms["cond_site"].get("CPF", 78), ms["cond_site"].get("PAP", 78))
    w.put("OIW", "ACE", round(r.uniform(18, 32) + w.p("oiw_k") * max(0.0, 76 - sep) + w.p("oiw_add"), 1))
    cpf = ms["cond_site"].get("CPF", 78)
    w.put("ALARM-RATE", "ACE", round(w.p("alarm_base") * (1 + w.p("alarm_cond_k") * (78 - cpf) / 100) * r.uniform(0.93, 1.07), 1))
    iow = sum(1 for e in w.events_true if e["type"] == "IOW excursion" and e["date"].year == w.m.year and e["date"].month == w.m.month)
    w.put("IOW-EXC", "ACE", iow + poisson(r, w.p("iow_unlogged")))
    off_trips = len(ms.get("trips_off", set()))
    off_ev = sum(1 for e in ms.get("events_month", []) if e["site"] in ("PAP", "CHB", "SAP") and e["type"] in ("SCE test failure", "PSE Tier 2", "PSE Tier 1"))
    boat = round(w.p("boat_base") * r.uniform(0.94, 1.06) + 0.6 * off_trips + off_ev + w.p("boat_add"))
    heli = round(w.p("heli_base") * r.uniform(0.92, 1.08) + 0.5 * off_trips + 0.5 * off_ev)
    w.put("BOAT-TRIPS", "ACE", boat); w.put("HELI", "ACE", heli)
    ms.update(oil_bbl_d=tot, gas_mmscfd=gas, boats=boat, heli=heli, flare=fl)
