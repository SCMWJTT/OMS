"""Section 11 Outputs: write the run as a data pack in exactly the shapes of the ONE Data Standard and Process Data Requirement,
plus the answer key in truth/."""
import collections, datetime as dt, json, os, shutil
from .util import D, header, read_csv, write_csv, ts, fmt, months, ym
from .controls import rating

FIXED = ["AIM-REG-002", "BPM-REG-001", "BPM-VAL-001", "BPM-CAP-001", "OMS-REG-001_objectives", "OMS-REG-001_opportunities",
         "DOC-REG-001", "DOC-REG-001_revisions", "DOC-REG-001_reads", "CI-REG-001", "CI-REG-001_history"]
FIRST_CASE = D("2023-10-01")
STAFF_GAP = dict(kpi_id="STAFF-GAP", name="Workload above staffed capacity", unit="FTE", category="People", family="leading", oms_tag="3.2", element="3",
                 owner="Adrian Achong — VP Human Resources", better="down", scope="ACE", headline="", chart="bar", decimals="1", frequency="monthly",
                 source="Calculated: maintenance workload hours not covered by staff in normal hours or overtime, ÷ 150 hours per FTE (planning and CMMS data)")


def write_pack(w, pack, run_info):
    root = os.path.join(w.root, "packs", pack)
    if os.path.exists(root): shutil.rmtree(root)
    reg = os.path.join(root, "registers"); os.makedirs(reg)
    base_reg = os.path.join(w.base_pack, "registers")
    end_dt = dt.datetime.combine(w.end + dt.timedelta(days=1), dt.time())
    counts = {}
    hdr = lambda n: header(os.path.join(base_reg, n + ".csv"))
    # ---------------- fixed company facts, copied
    for n in FIXED:
        shutil.copyfile(os.path.join(base_reg, n + ".csv"), os.path.join(reg, n + ".csv"))
    shutil.copyfile(os.path.join(base_reg, "README.md"), os.path.join(reg, "README.md"))
    # ---------------- events (recorded) with IDs
    evs = sorted([e for e in w.events_rec if w.start <= e["date"] <= w.end], key=lambda e: (e["date"], e["type"]))
    seq = collections.Counter()
    for e in evs:
        seq[e["date"].year] += 1; e["event_id"] = f"EV-{e['date'].year}-{seq[e['date'].year]:03d}"
    rows = [dict(e, date=e["date"].isoformat()) for e in evs]
    counts["INC-REG-001_events"] = write_csv(os.path.join(reg, "INC-REG-001_events.csv"), rows, hdr("INC-REG-001_events"))
    acts = sorted([a for a in w.actions if a["event"].get("event_id")], key=lambda a: (a["event"]["date"], a["event"]["event_id"]))
    aseq = collections.Counter(); arows = []
    for a in acts:
        y = a["event"]["date"].year; aseq[y] += 1
        closed = a["closed"] if a["closed"] and a["closed"] <= w.end else None
        arows.append(dict(action_id=f"ACT-{y}-{aseq[y]:03d}", event_id=a["event"]["event_id"], title=a["title"], owner=a["owner"], due=a["due"].isoformat(),
                          closed=closed.isoformat() if closed else "", result=a.get("result", "") if closed else ""))
    counts["INC-REG-001_actions"] = write_csv(os.path.join(reg, "INC-REG-001_actions.csv"), arows, hdr("INC-REG-001_actions"))
    # ---------------- controls and their health
    st = w.state["ctl"]
    hrows = []
    for x in st["rows"]:
        if not ("2024-01-01" <= x["date"] <= w.end.isoformat()): continue
        ref = x["event_ref"]; eid = ref.get("event_id", "") if isinstance(ref, dict) else ""
        if isinstance(ref, dict) and not eid: continue
        hrows.append(dict(control_id=x["control_id"], date=x["date"], health=x["health"], event_id=eid, note=x["note"]))
    hrows.sort(key=lambda x: (x["control_id"], x["date"]))
    counts["RSK-REG-002_health"] = write_csv(os.path.join(reg, "RSK-REG-002_health.csv"), hrows, hdr("RSK-REG-002_health"))
    last = {}
    for x in hrows: last[x["control_id"]] = x
    crow = []
    for c in st["list"]:
        c2 = {k: v for k, v in c.items()}
        if c["control_id"] in last: c2["health"] = last[c["control_id"]]["health"]; c2["health_date"] = last[c["control_id"]]["date"]
        crow.append(c2)
    counts["RSK-REG-002"] = write_csv(os.path.join(reg, "RSK-REG-002.csv"), crow, hdr("RSK-REG-002"))
    # ---------------- risks
    rh = [x for x in st["rhist"] if x["date"] <= w.end.isoformat()]
    counts["RSK-REG-001_history"] = write_csv(os.path.join(reg, "RSK-REG-001_history.csv"), rh, hdr("RSK-REG-001_history"))
    lastr = {}
    for x in rh: lastr[x["risk_id"]] = x
    rrows = []
    for k in st["risks"]:
        k2 = dict(k); lr = lastr.get(k["risk_id"])
        if lr and lr["reason"] != "Baseline":
            k2["current_l"] = lr["likelihood"]; k2["current_rating"] = lr["rating"]
            n = sum(1 for x in rh if x["risk_id"] == k["risk_id"] and x["reason"] != "Baseline")
            k2["version"] = str(int(k.get("version") or 1) + n); k2["change_reason"] = f"{lr['reason']} {lr['date']}"; k2["last_review"] = lr["date"]
        rrows.append(k2)
    counts["RSK-REG-001"] = write_csv(os.path.join(reg, "RSK-REG-001.csv"), rrows, hdr("RSK-REG-001"))
    # ---------------- SCE register (test dates move with the run)
    sces = []
    for s in w.state["assets"]["sces"]:
        s2 = dict(s); s2["status"] = "Available" if D(s["next_due"]) >= w.end else "Deviation"; sces.append(s2)
    counts["AIM-REG-001"] = write_csv(os.path.join(reg, "AIM-REG-001.csv"), sces, hdr("AIM-REG-001"))
    # ---------------- process ledgers and the MOC register
    for key, pid in (("moc", "ACE-MOC-PRS-001"), ("aim", "ACE-AIM-PRS-001")):
        P = w.state[key]
        cases = [c for c in P.cases if c["opened"] < end_dt and (c["opened"].date() >= FIRST_CASE or not c["closed"] or c["closed"].date() >= w.start)]
        cases.sort(key=lambda c: c["opened"])
        cseq = collections.Counter()
        for c in cases:
            y = c["opened"].year; cseq[y] += 1
            c["case_id"] = (f"MOC-{y}-{cseq[y]:03d}" if key == "moc" else f"INS-{y}-{cseq[y]:03d}")
            if c["closed"] and c["closed"] >= end_dt: c["closed"] = None
        crow, erow = [], []
        for c in cases:
            rows_ = [x for x in c["rows"] if x["finished"] < end_dt]
            for x in rows_:
                erow.append(dict(case_id=c["case_id"], step_id=x["step_id"], lane=x["lane"], arrived=ts(x["arrived"]), started=ts(x["started"]), finished=ts(x["finished"]),
                                 branch=x["branch"], rework=x["rework"], wait_reason=x["wait_reason"], rework_reason=x["rework_reason"], trip=x["trip"]))
            outcome = c["outcome"] if c["closed"] else "Open"
            if key == "moc":
                cls = c.get("cls") or c["tmpl_cls"]
                due = c.get("due") or (c["opened"] + dt.timedelta(days={"C1": 30, "C2": 75, "C3": 150}[cls])).date()
                crow.append(dict(case_id=c["case_id"], process_id=pid, revision=c["revision"], site=c["site"], cls=cls, category=c["category"], title=c["title"],
                                 ref=c["case_id"], opened=ts(c["opened"]), closed=ts(c["closed"]) if c["closed"] else "", outcome=outcome, due=due.isoformat(),
                                 value_key=f"MOC_BENEFIT_{cls}"))
                c["_due"] = due; c["_cls"] = cls; c["_rows"] = rows_
            else:
                crow.append(dict(case_id=c["case_id"], process_id=pid, revision=c["revision"], site=c["site"], asset_id=c["asset_id"], tag=c["tag"], technique=c["technique"],
                                 title=c["title"], ref=c["ref"], opened=ts(c["opened"]), closed=ts(c["closed"]) if c["closed"] else "", outcome=outcome,
                                 due=c["due"].isoformat(), deferred_to=c["deferred_to"].isoformat() if c.get("deferred_to") else "",
                                 trips=len({x["trip"] for x in rows_ if x["trip"]})))
        counts[f"BPM-LOG-{pid}_cases"] = write_csv(os.path.join(reg, f"BPM-LOG-{pid}_cases.csv"), crow, hdr(f"BPM-LOG-{pid}_cases"))
        counts[f"BPM-LOG-{pid}_events"] = write_csv(os.path.join(reg, f"BPM-LOG-{pid}_events.csv"), erow, hdr(f"BPM-LOG-{pid}_events"))
        if key == "moc":
            model = w.models[pid]; steps = {s["id"]: s for s in model["steps"]}; lanes = {l["id"]: l["role"] for l in model["lanes"]}
            mreg, msteps = [], []
            for c in cases:
                rows_ = c["_rows"]; done = {x["step_id"] for x in rows_}
                if c["closed"]: status = "Closed" if c["outcome"] == "Closed" else "Cancelled / superseded"
                elif "S09" in done or "S10" in done: status = "Operating / verification"
                elif c.get("approved") and c["approved"] < end_dt: status = "Approved for implementation"
                else: status = "Registered"
                appr = c["approved"].date().isoformat() if c.get("approved") and c["approved"] < end_dt else ""
                ev = c.get("event") or {}
                mreg.append(dict(moc_id=c["case_id"], title=c["title"], site=c["site"], system=c["system"], category=c["category"], class_=c["_cls"], type=c["type"],
                                 status=status, raised=c["opened"].date().isoformat(), approved=appr, closed=c["closed"].date().isoformat() if c["closed"] else "",
                                 target_close=c["_due"].isoformat(), temp_expiry=(c["approved"].date() + dt.timedelta(days=90)).isoformat() if (c["type"] == "Temporary" and appr) else "",
                                 originator=c["originator"], coordinator=c["coordinator"], approver=c["approver"], risk_ids=c["risk_ids"], controls=c["controls"],
                                 documents=c["documents"], event_id=ev.get("event_id", ""), storyline=c.get("storyline", "")))
                for x in rows_:
                    msteps.append(dict(moc_id=c["case_id"], step=x["step_id"], name=steps[x["step_id"]]["name"], role=lanes[x["lane"]], entered=x["arrived"].date().isoformat(),
                                       left=x["finished"].date().isoformat()))
                if c.get("plant_ref"): c["plant_ref"]["_moc"] = c["case_id"]
            counts["MOC-REG-001"] = write_csv(os.path.join(reg, "MOC-REG-001.csv"), mreg, hdr("MOC-REG-001"))
            counts["MOC-REG-001_steps"] = write_csv(os.path.join(reg, "MOC-REG-001_steps.csv"), msteps, hdr("MOC-REG-001_steps"))
    # ---------------- ledgers for the processes driven by their model's drivers block (generic columns, ONE Process Data Requirement)
    from .flows import PREFIX
    GEN = ["case_id", "process_id", "revision", "site", "cls", "title", "ref", "opened", "closed", "outcome", "due"]
    for pid, P in w.state.get("flows", {}).get("procs", {}).items():
        cases = [c for c in P.cases if c["opened"] < end_dt and (c["opened"].date() >= FIRST_CASE or not c["closed"] or c["closed"].date() >= w.start)]
        keep = getattr(P, "write", P.sample) / P.sample     # busy processes: write only a share of the simulated cases (every k-th, fixed)
        if keep < 1:
            k = max(1, round(1 / keep)); cases = [c for c in cases if c["seqno"] % k == 0]
        cases.sort(key=lambda c: c["opened"])
        width = 4 if P.sample < 1 or len(cases) > 2500 else 3
        crow, erow = [], []
        for c in cases:
            c["case_id"] = f"{PREFIX.get(pid, 'CASE')}-{c['year']}-{c['seqno']:0{width}d}"
            if c["closed"] and c["closed"] >= end_dt: c["closed"] = None
            rows_ = [x for x in c["rows"] if x["finished"] < end_dt]
            for x in rows_:
                erow.append(dict(case_id=c["case_id"], step_id=x["step_id"], lane=x["lane"], arrived=ts(x["arrived"]), started=ts(x["started"]), finished=ts(x["finished"]),
                                 branch=x["branch"], rework=x["rework"], wait_reason=x["wait_reason"], rework_reason=x["rework_reason"], trip=x["trip"]))
            ref = c.get("ref", "")
            if c.get("ref_event"): ref = c["ref_event"].get("event_id", ref)
            crow.append(dict(case_id=c["case_id"], process_id=pid, revision=c["revision"], site=c["site"], cls=c.get("cls", ""), title=c["title"], ref=ref,
                             opened=ts(c["opened"]), closed=ts(c["closed"]) if c["closed"] else "", outcome=c["outcome"] if c["closed"] else "Open", due=c["due"].isoformat()))
        counts[f"BPM-LOG-{pid}_cases"] = write_csv(os.path.join(reg, f"BPM-LOG-{pid}_cases.csv"), crow, GEN)
        counts[f"BPM-LOG-{pid}_events"] = write_csv(os.path.join(reg, f"BPM-LOG-{pid}_events.csv"), erow, hdr("BPM-LOG-ACE-MOC-PRS-001_events"))
    # ---------------- scenario log for the process pages
    scn = []
    for c in w.scn.get("changes", []):
        x = c.get("scn")
        if not x: continue
        ref = x.get("ref", "")
        if x.get("ref_plant"):
            pl = next((p for p in w.plants if p.get("id") == x["ref_plant"]), None)
            if pl and pl.get("_event"): ref = pl["_event"].get("event_id", "")
        scn.append(dict(date=c.get("date") or (c["from"] + "-01"), process_id=x["process_id"], kind=x["kind"], description=x["description"], step_id=x.get("step_id", ""), ref=ref))
    scn.sort(key=lambda x: x["date"])
    counts["BPM-SCN-001"] = write_csv(os.path.join(reg, "BPM-SCN-001.csv"), scn, hdr("BPM-SCN-001"))
    fin = [x for x in w.state["fin_rows"] if "2024-01" <= x["month"] <= ym(w.kpi_end)]
    counts["FIN-REG-001"] = write_csv(os.path.join(reg, "FIN-REG-001.csv"), fin, ["month", "category", "currency", "amount", "amount_ttd_m"])
    # ---------------- KPIs
    kdir = os.path.join(root, "kpi"); os.makedirs(os.path.join(kdir, "history"))
    defs = [dict(d) for d in w.kpi_defs] + [STAFF_GAP]
    write_csv(os.path.join(kdir, "kpis.csv"), defs, list(w.kpi_defs[0].keys()))
    shutil.copyfile(os.path.join(w.base_pack, "kpi", "targets.csv"), os.path.join(kdir, "targets.csv"))
    mlist = [ym(m) for m in months(w.start, w.kpi_end)]
    nrows = 0
    for d in defs:
        sites = w.kpi_sites.get(d["kpi_id"], ["ACE"])
        dec = int(d.get("decimals") or 0); rows = []
        for mo in mlist:
            for s in sites:
                v = w.kpi.get((d["kpi_id"], s), {}).get(mo)
                if v is None: continue
                rows.append(dict(month=mo, site=s, value=fmt(v, dec), note=w.kpi_note.get((d["kpi_id"], s, mo), "")))
        nrows += write_csv(os.path.join(kdir, "history", d["kpi_id"] + ".csv"), rows, ["month", "site", "value", "note"])
    counts["kpi rows"] = nrows
    # ---------------- the guide for this reality (written by hand from the results, kept in sim/guides/)
    g = os.path.join(w.root, "sim", "guides", pack + ".md")
    if os.path.exists(g): shutil.copyfile(g, os.path.join(root, "guide.md"))
    # ---------------- timeline (ONE Data Standard Part G), then news and highlights written from it
    from . import timeline
    counts["timeline moments"] = timeline.write(w, root)
    counts["news stories, highlights"] = getattr(w, "news_counts", (0, 0))
    # ---------------- answer key
    tdir = os.path.join(root, "truth"); os.makedirs(os.path.join(tdir, "true_kpis"))
    for (k, s), vals in w.kpi_true.items():
        pass
    for k in sorted({k for (k, s) in w.kpi_true}):
        rows = [dict(month=mo, site=s, value=v, recorded=w.kpi.get((k, s), {}).get(mo, "")) for (kk, s), vals in sorted(w.kpi_true.items()) if kk == k for mo, v in sorted(vals.items()) if mo in mlist]
        write_csv(os.path.join(tdir, "true_kpis", k + ".csv"), rows, ["month", "site", "value", "recorded"])
    prows = []
    for p in w.plant_log:
        ref = p["ref"]; rid = ref.get("event_id", "") if isinstance(ref, dict) else ref
        prows.append(dict(p, ref=rid))
    for c in w.scn.get("changes", []):
        if "set" in c or "event" in c:
            what = c.get("note") or (c["scn"]["description"] if c.get("scn") else json.dumps({k: v for k, v in c.items() if k not in ("scn",)}))
            prows.append(dict(date=c.get("date") or c["from"], kind="set" if "set" in c else c["event"], what=what,
                              should_cause=c.get("should_cause", ""), one_view=c.get("view", ""), expected_by=c.get("expected_by", ""), ref=""))
    prows.sort(key=lambda x: str(x["date"]))
    write_csv(os.path.join(tdir, "plants.csv"), prows, ["date", "kind", "what", "should_cause", "one_view", "expected_by", "ref"])
    srows = [x for x in w.monthly_state if x["month"] >= "2024-01"]
    write_csv(os.path.join(tdir, "state.csv"), srows, list(srows[0].keys()))
    json.dump(run_info, open(os.path.join(tdir, "run.json"), "w"), indent=2)
    json.dump(dict(id=pack, name=w.scn.get("pack_name", pack), company="Acme Caribbean Energy (ACE), fictional", description=w.scn.get("description", ""),
                   period={"from": ym(w.start), "to": ym(w.kpi_end)}, made_by="simulated", scenario=run_info["scenario"], seed=w.seed,
                   engine_version=run_info["engine_version"], parameters=run_info["parameters"], created=run_info["run_date"],
                   data_standard="ONE Data Standard v1.0 (standards/data/ONE_Data_Standard.md)", answer_key="truth/ (not shown on the site)"),
              open(os.path.join(root, "pack.json"), "w"), indent=2)
    return counts
