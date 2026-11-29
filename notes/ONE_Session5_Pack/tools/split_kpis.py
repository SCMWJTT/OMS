#!/usr/bin/env python3
"""One-time conversion (Session 5): registers/PRF-REG-001_kpis.csv + PRF-REG-001_monthly.csv
-> data/kpi/kpis.csv, data/kpi/targets.csv, data/kpi/history/<KPI>.csv
and adds new ACE KPIs for the thin elements (1, 2, 3, 4, 5, 7, 8, 10) with curated history.
Usage: python3 split_kpis.py <repo-root>"""
import csv, os, re, sys, random
from collections import defaultdict

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
R = lambda p: os.path.join(ROOT, p)
random.seed(20261129)

kpis = list(csv.DictReader(open(R("registers/PRF-REG-001_kpis.csv"), encoding="utf-8")))
monthly = list(csv.DictReader(open(R("registers/PRF-REG-001_monthly.csv"), encoding="utf-8")))
MONTHS = sorted({m["month"] for m in monthly})

# how a real company gets each measure (category default, then overrides)
SRC_CAT = {
    "Production": "Production accounting system (daily allocated volumes, monthly close)",
    "Measurement": "Metering and allocation system; monthly allocation report",
    "Exposure": "Time-keeping and payroll; contractor timesheets",
    "Personal safety": "Incident management system (classified events)",
    "Process safety": "Incident management system (API RP 754 tiers)",
    "Environment": "Environmental monitoring and emissions inventory",
    "Asset integrity": "Maintenance system (CMMS) work orders and inspection system",
    "Maintenance": "Maintenance system (CMMS) work orders",
    "Control of work": "Permit to work system and monthly permit sampling",
    "Change": "MOC and deviation registers",
    "Assurance": "Action tracking system and audit register",
    "People": "Training and competence system",
    "Logistics": "Logistics booking system and vessel/aircraft logs",
    "Finance": "Finance system (ERP), monthly management accounts",
    "Documents": "Document control system (ONE)",
}
SRC = {"IOW-EXC": "Process historian, IOW excursion log", "ALARM-RATE": "Alarm management system (CPF DCS alarm log)",
       "TRIR": "Calculated: recordable cases x 200,000 / hours worked, 12-month rolling", "LIFT-COST": "Finance system: operating cost / production (boe)",
       "PROD-EFF": "Calculated: actual / (actual + deferred) production", "GHG": "Emissions inventory (fuel, flare and vent factors)"}
CHART = {"%": "line", "count": "bar", "rate": "line"}

HEADLINE = {"DOCS-ONE", "DOCS-OVERDUE", "DEV-OPEN", "TRAIN-COMP", "PROD-GAS", "GAS-DCQ", "MOC-OVERDUE", "MOC-OPEN",
            "SCE-DONE", "INSP-DONE", "PM-COMP", "PTW-NC", "TRIR", "NEAR-MISS", "ACT-OVERDUE", "AUDIT-FIND"}

def parse_target(t):
    """'≥ 6,600 (2026)' -> ('≥', 6600). Text kept as written for display."""
    t = (t or "").strip()
    if " vs " in t: return ("", "")  # relative targets are shown as text only
    m = re.match(r"^(≥|>=|>|≤|<=|<|=)?\s*(-?[\d,.]+)", t)
    if not m: return ("", "")
    op = {">=": "≥", "<=": "≤"}.get(m.group(1) or "=", m.group(1) or "=")
    return (op, m.group(2).replace(",", ""))

OBJ_FOR = {"PROD-OIL": "OBJ-26-04", "GAS-DCQ": "OBJ-26-05", "ALLOC-IMB": "OBJ-26-05", "LTI": "OBJ-26-01", "TRIR": "OBJ-26-01", "PSE-T1": "OBJ-26-02",
           "PSE-T2": "OBJ-26-02", "SCE-OVERDUE": "OBJ-26-06", "FLARE": "OBJ-26-07", "DOCS-ONE": "OBJ-26-08", "LIFT-COST": "OBJ-26-09", "TRAIN-COMP": "OBJ-26-10", "ALARM-RATE": "OBJ-25-05"}

# current role holders (staff changes after the targets were set): owners follow the role, set_by stays historical
CURRENT = {"Marc Gomes — Maintenance & Integrity Manager": "Keisha Ramnarine — Maintenance & Integrity Manager",
           "Adrian Rodriguez — Permit to Work Coordinator (Offshore)": "Adrian Boissiere — Permit to Work Coordinator (Offshore)"}

# ---------- new KPIs (thin elements) ----------
NEW = [
    # id, name, unit, category, family, tag, owner, better, target, start, end, noise, decimals, source
    ("LEAD-VISITS", "Leadership site visits", "count", "Leadership", "leading", "1.6", "Satesh Sankar — Chief Executive Officer", "up", "≥ 10 per month", 5, 11, 2, 0, "Leadership visit log (ONE)"),
    ("OBJ-TRACK", "Annual objectives on track", "%", "Objectives", "leading", "2.4", "Gary Ho Sing — Manager, Strategy & Planning", "up", "≥ 80", 60, 78, 4, 0, "Objectives register (OMS-REG-001), quarterly status by objective owner"),
    ("COMP-SCR", "Safety-critical roles with verified competence", "%", "People", "leading", "3.3", "Andrea Farfan — Learning & Competence Manager", "up", "≥ 95", 81, 93, 1.5, 1, "Competence assurance records in the training system"),
    ("VAC-CRIT", "Critical roles vacant", "count", "People", "leading", "3.2", "Adrian Achong — VP Human Resources", "down", "≤ 2", 6, 3, 1, 0, "HR system position list (critical role flag)"),
    ("GRIEV-CLOSE", "Community grievances closed within 30 days", "%", "Stakeholders", "leading", "4.3", "Rodney Garcia — VP Communications & Corporate Services", "up", "≥ 90", 70, 88, 6, 0, "Community grievance log"),
    ("RISK-REVIEW", "Risk reviews overdue", "count", "Risk", "leading", "5.2", "George Habib — VP HSE & Compliance", "down", "0", 9, 2, 1.5, 0, "Risk register (RSK-REG-001) review dates"),
    ("PROC-CURRENT", "Procedures within their review date", "%", "Documents", "leading", "7.1", "Sanjay Jagessar — Information Management Lead", "up", "≥ 95", 74, 90, 2, 1, "Document control system (ONE): review dates of Level 4 documents"),
    ("PROC-FB", "Procedure feedback items open", "count", "Documents", "leading", "7.4", "Sanjay Jagessar — Information Management Lead", "down", "≤ 10", 34, 14, 3, 0, "ONE comments and suggested edits on procedures"),
    ("DRILLS", "Emergency drills completed to plan", "%", "Emergency", "leading", "7.5", "George Habib — VP HSE & Compliance", "up", "100", 80, 96, 6, 0, "Emergency response drill schedule and drill reports"),
    ("STOP-WORK", "Stop-work interventions recorded", "count", "Control of work", "leading", "8.4", "Christina Bain — HSE Manager", "up", "≥ 6 per month", 2, 7, 2, 0, "Observation and intervention cards"),
    ("AUDIT-PLAN", "Assurance programme completed to plan", "%", "Assurance", "leading", "10.1", "Nicole Lange — Head of Internal Audit & Risk Assurance", "up", "≥ 90", 72, 91, 4, 0, "Audit programme schedule (cumulative for the year)"),
    ("AUDIT-ACT", "Audit actions closed on time", "%", "Assurance", "lagging", "10.3", "Dillon Haddad — Compliance & Assurance Manager", "up", "≥ 85", 58, 82, 5, 0, "Action tracking system (audit-sourced actions)"),
]
for n in NEW: HEADLINE.add(n[0])

def series(start, end, noise, dec, lo=0, hi=None):
    out, N = [], len(MONTHS)
    for i, _ in enumerate(MONTHS):
        v = start + (end - start) * (i / (N - 1)) ** 0.8 + random.gauss(0, noise)
        v = max(lo, v if hi is None else min(hi, v))
        out.append(round(v, dec) if dec else int(round(v)))
    return out

os.makedirs(R("data/kpi/history"), exist_ok=True)
DEF_COLS = ["kpi_id", "name", "unit", "category", "family", "oms_tag", "element", "owner", "better", "scope", "headline", "chart", "decimals", "frequency", "source"]
TGT_COLS = ["kpi_id", "year", "site", "target", "operator", "value", "objective_id", "set_by", "set_on", "basis", "amber_at"]
defs, tgts, nfiles, nrows = [], [], 0, 0
BASIS26 = "Set at the January 2026 Management Review (OMS 10.5) after the Q4 2025 OMS audit"
BASIS25 = "Set at the January 2025 Management Review (OMS 10.5)"

by_kpi = defaultdict(list)
for m in monthly: by_kpi[m["kpi_id"]].append(m)

for k in kpis:
    unit = k["unit"]; dec = 1 if unit in ("%", "rate", "weeks", "mg/l") else 2 if unit == "US$/boe" else 0
    tag = k["oms_tag"]
    defs.append({"kpi_id": k["kpi_id"], "name": k["name"], "unit": unit, "category": k["category"], "family": k["family"], "oms_tag": tag,
                 "element": tag.split(".")[0] if tag else "", "owner": CURRENT.get(k["owner"], k["owner"]), "better": k["better"], "scope": k["scope"],
                 "headline": "yes" if k["kpi_id"] in HEADLINE else "", "chart": CHART.get(unit, "line"), "decimals": dec, "frequency": "monthly",
                 "source": SRC.get(k["kpi_id"], SRC_CAT.get(k["category"], ""))})
    if k["target"]:
        op, val = parse_target(k["target"])
        tgts.append({"kpi_id": k["kpi_id"], "year": "2026", "site": "ACE", "target": re.sub(r"\s*\(20\d\d\)", "", k["target"]), "operator": op, "value": val,
                     "objective_id": OBJ_FOR.get(k["kpi_id"], ""), "set_by": k["owner"], "set_on": "2026-01-20", "basis": BASIS26})
    rows = by_kpi[k["kpi_id"]]
    with open(R(f"data/kpi/history/{k['kpi_id']}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["month", "site", "value", "note"])
        for r in rows: w.writerow([r["month"], r["site"], r["value"], ""]); nrows += 1
    nfiles += 1

# 2025 targets for the KPIs that had 2025 objectives (shows that targets change year to year)
for kid, t, op, v, obj in [("PROD-OIL", "≥ 7,000", "≥", "7000", "OBJ-25-03"), ("GAS-DCQ", "≥ 98", "≥", "98", "OBJ-25-04"), ("LTI", "0", "=", "0", "OBJ-25-01"),
                           ("PSE-T1", "0", "=", "0", "OBJ-25-02"), ("ALARM-RATE", "< 6", "<", "6", "OBJ-25-05")]:
    tgts.append({"kpi_id": kid, "year": "2025", "site": "ACE", "target": t, "operator": op, "value": v, "objective_id": obj,
                 "set_by": next(d["owner"] for d in defs if d["kpi_id"] == kid), "set_on": "2025-01-21", "basis": BASIS25})

for (kid, name, unit, cat, fam, tag, owner, better, target, s, e, noise, dec, src) in NEW:
    defs.append({"kpi_id": kid, "name": name, "unit": unit, "category": cat, "family": fam, "oms_tag": tag, "element": tag.split(".")[0], "owner": owner,
                 "better": better, "scope": "ACE", "headline": "yes", "chart": CHART.get(unit, "line"), "decimals": dec, "frequency": "monthly", "source": src})
    op, val = parse_target(target)
    tgts.append({"kpi_id": kid, "year": "2026", "site": "ACE", "target": target, "operator": op, "value": val, "objective_id": "",
                 "set_by": owner, "set_on": "2026-01-20", "basis": BASIS26})
    vals = series(s, e, noise, dec, 0, 100 if unit == "%" else None)
    with open(R(f"data/kpi/history/{kid}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["month", "site", "value", "note"])
        for m, v in zip(MONTHS, vals):
            note = "Tracking started with ONE launch" if (m == "2026-01" and kid in ("PROC-FB",)) else ""
            w.writerow([m, "ACE", v, note]); nrows += 1
    nfiles += 1

with open(R("data/kpi/kpis.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, DEF_COLS); w.writeheader(); w.writerows(defs)
with open(R("data/kpi/targets.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, TGT_COLS); w.writeheader(); w.writerows(tgts)

els = defaultdict(int)
for d in defs:
    if d["headline"]: els[d["element"]] += 1
print(f"{len(defs)} KPI definitions ({len(NEW)} new), {len(tgts)} targets, {nfiles} history files, {nrows} history rows written")
print("Headline KPIs per element:", dict(sorted(els.items(), key=lambda x: int(x[0] or 0))))
