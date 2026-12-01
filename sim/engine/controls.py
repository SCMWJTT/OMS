"""Spec 7.7 Controls and risk. Control health moves with tests, overdue work, asset condition and events;
risks are re-rated on the ACE risk matrix from the health of their controls and recent events."""
import collections, datetime as dt
from .util import D, clamp, month_end, next_month

MATRIX = {"E": "MHHVV", "D": "MMHHV", "C": "LMMHH", "B": "LLMMH", "A": "LLLMM"}
BAND = {"L": "Low", "M": "Medium", "H": "High", "V": "Very High"}
LS = "ABCDE"


def rating(L, C):
    return BAND[MATRIX[L][int(C) - 1]]


def word(h):
    return "Effective" if h >= 70 else ("Degraded" if h >= 40 else "Failed")


def init(w):
    r = w.rng("controls-init")
    ctrls = w.reg("RSK-REG-002")
    for c in ctrls:
        c["h"] = clamp(w.p("health0") + r.gauss(0, 8), 35, 99)
        c["iv"] = int((c.get("test_interval") or "12 months").split()[0] or 12)
        c["last"] = None; c["word"] = None; c["eff"] = D(c["effective"]) if c.get("effective") else None
    risks = w.reg("RSK-REG-001")
    base = {}
    for h in w.reg("RSK-REG-001_history"):
        if h["reason"] == "Baseline" and h["risk_id"] not in base: base[h["risk_id"]] = h
    for k in risks:
        b = base.get(k["risk_id"])
        k["L0"] = b["likelihood"] if b else k["current_l"]; k["C0"] = int(b["consequence"]) if b else int(k["current_c"])
        k["L"] = k["L0"]; k["flag"] = None
    w.state["ctl"] = {"list": ctrls, "by_id": {c["control_id"]: c for c in ctrls}, "risks": risks, "rows": [], "rhist": []}


def hit(w, cid, date, event_id_ref, note):
    st = w.state["ctl"]; c = st["by_id"].get(cid)
    if not c: return
    c["h"] = max(5, c["h"] - w.p("h_event_hit"))
    nw = word(c["h"])
    st["rows"].append(dict(control_id=cid, date=date.isoformat(), health=nw, event_ref=event_id_ref, note=note))
    c["word"] = nw


def flag_risk(w, rid, date):
    for k in w.state["ctl"]["risks"]:
        if k["risk_id"] == rid: k["flag"] = date


def month(w):
    r = w.rng("controls"); st = w.state["ctl"]; ms = w.mstate; me = month_end(w.m)
    a_by = w.state["assets"]["by_id"]
    bw = ms.get("backlog_wk", 4)
    for c in st["list"]:
        # the barrier exists from the start; its record in the Controls Register starts when its document became effective
        if c.get("due") is None:
            c["due"] = w.m; c["last"] = None
        live = c["eff"] is not None and c["eff"] <= me
        if live and c["word"] is None:
            if c["eff"] >= D("2024-01-01"):
                st["rows"].append(dict(control_id=c["control_id"], date=c["eff"].isoformat(), health="Not tested", event_ref="", note="Document effective"))
            c["word"] = "Not tested"; c["first_rec"] = True
        due = c["due"] <= w.m
        overdue = due and c["last"] is not None and (w.m - c["last"]).days > 31 * c["iv"] + 31
        site = (c.get("risk_id") or "R-HOF").split("-")[1]
        cult = w.p("culture", site=site)
        decay = w.p("h_decay") * (1 + (1 if overdue else 0) + max(0.0, bw - 4) * w.p("h_backlog_k")) \
                * (1 + w.p("h_culture_k") * max(0.0, w.p("culture_ref") - cult) / w.p("culture_ref"))
        a = a_by.get(c.get("asset_id") or "")
        if a: decay += w.p("h_asset_k") * max(0.0, 75 - a["cond"]) / 10
        c["h"] = clamp(c["h"] - decay * r.uniform(0.6, 1.4), 5, 100)
        if due and r.random() < ms.get("sce_frac", 0.97) * (0.85 if c["iv"] <= 3 else 1.0):
            passed = r.random() < c["h"] / 100
            if passed: c["h"] = min(100, c["h"] + w.p("h_restore") * r.uniform(0.6, 1.2))
            else: c["h"] = max(5, c["h"] - 12)
            day = w.m + dt.timedelta(days=r.randint(0, me.day - 1))
            nw = word(c["h"])
            if live and day >= c["eff"] and (c.get("first_rec") or nw != c["word"]):
                note = "First test or sample" if c.get("first_rec") else ("Overdue tests completed" if overdue else ("Test passed" if passed else "Test failed"))
                st["rows"].append(dict(control_id=c["control_id"], date=day.isoformat(), health=nw, event_ref="", note=note))
                c["word"] = nw; c["first_rec"] = False
            c["last"] = w.m
            nm = w.m
            for _ in range(c["iv"]): nm = next_month(nm)
            c["due"] = nm
    # site health for the events module
    by_site = collections.defaultdict(list)
    for c in st["list"]:
        if True:
            site = (c.get("risk_id") or "R-HOF").split("-")[1]
            by_site[site].append(c["h"])
    allh = [c["h"] for c in st["list"]] or [80]
    ms["health_site"] = {k: sum(v) / len(v) for k, v in by_site.items()}
    ms["health_all"] = sum(allh) / len(allh)
    # ---- risk re-rating (quarterly, and after linked events)
    quarter = w.m.month in (1, 4, 7, 10) and w.m >= D("2024-04-01")
    if w.m == D("2024-01-01"):
        for k in st["risks"]:
            st["rhist"].append(dict(risk_id=k["risk_id"], date="2024-01-01", likelihood=k["L"], consequence=k["C0"], rating=rating(k["L"], k["C0"]), reason="Baseline"))
    for k in st["risks"]:
        ev = bool(k["flag"])
        if ev: k["serious"] = k["flag"]
        recent = k.get("serious") and (w.m - k["serious"]).days < 365   # a serious event keeps the likelihood raised for a year
        if not (quarter or ev) or w.m < D("2024-01-01"): continue
        hs = [c["h"] for c in st["list"] if c.get("risk_id") == k["risk_id"]]
        avg = sum(hs) / len(hs) if hs else w.p("risk_h_ref")
        shift = round((w.p("risk_h_ref") - avg) / w.p("risk_h_step")) + (1 if (ev or recent) else 0)
        nl = LS[int(clamp(LS.index(k["L0"]) + shift, 0, 4))]
        if nl != k["L"]:
            day = (max(k["flag"] + dt.timedelta(days=3), w.m) if ev else w.m + dt.timedelta(days=r.randint(5, 25)))
            st["rhist"].append(dict(risk_id=k["risk_id"], date=day.isoformat(), likelihood=nl, consequence=k["C0"], rating=rating(nl, k["C0"]),
                                    reason="Event or review" if ev else "Quarterly review"))
            k["L"] = nl; k["changed"] = day
        k["flag"] = None
    high = sum(1 for k in st["risks"] if rating(k["L"], k["C0"]) in ("High", "Very High"))
    ms["risks_high"] = high
