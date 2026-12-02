#!/usr/bin/env python3
"""Calibration check (spec section 12): compares a simulated pack with the reference pack, month by month ranges.

  python3 sim/check.py ace-sim-baseline [reference-pack]

Prints a pass/fail table and writes packs/<pack>/truth/calibration.md. Exit code 0 even on fails (it is a report, not a gate)."""
import csv, os, statistics as st, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# measure, KPI, site, aggregation, tolerance rule
CHECKS = [
    ("Crude production, company (bbl/d)", "PROD-OIL", "ACE", "median", ("rel", 0.10)),
    ("Crude production, Pommerac A (bbl/d)", "PROD-OIL", "PAP", "median", ("rel", 0.10)),
    ("Crude production, land (bbl/d)", "PROD-OIL", "LND", "median", ("rel", 0.10)),
    ("Sales gas (MMscf/d)", "PROD-GAS", "ACE", "median", ("rel", 0.10)),
    ("Production efficiency (%)", "PROD-EFF", "ACE", "median", ("abs", 2.0)),
    ("Operating cost (TT$ million)", "OPEX", "ACE", "median", ("rel", 0.10)),
    ("Lifting cost (US$/boe)", "LIFT-COST", "ACE", "median", ("rel", 0.15)),
    ("Employee hours", "HRS-EMP", "ACE", "median", ("rel", 0.05)),
    ("Contractor hours", "HRS-CON", "ACE", "median", ("rel", 0.05)),
    ("Near misses reported a month", "NEAR-MISS", "*", "mean", ("rel", 0.30)),
    ("First aid cases a month", "FAC", "*", "mean", ("rel", 0.50)),
    ("Recordable cases, whole period", ["MTC", "RWC", "LTI"], "*", "total", ("range", 8, 22)),
    ("PSE Tier 3 a month", "PSE-T3", "*", "mean", ("rel", 0.50)),
    ("PSE Tier 2, whole period", "PSE-T2", "*", "total", ("range", 2, 9)),
    ("SCE work done on time (%)", "SCE-DONE", "ACE", "median", ("abs", 3.0)),
    ("PM compliance (%)", "PM-COMP", "ACE", "median", ("abs", 3.0)),
    ("Corrective backlog (weeks)", "BACKLOG-WK", "ACE", "median", ("abs", 0.8)),
    ("MOCs raised a month", "MOC-RAISED", "ACE", "mean", ("rel", 0.30)),
    ("Critical roles uncovered", "VAC-CRIT", "ACE", "median", ("abs", 1.5)),
    ("Inspections done to plan (%)", "INSP-DONE", "ACE", "median", ("abs", 5.0)),
    ("Open inspection deferrals", "DEFERRALS", "ACE", "median", ("abs", 2.0)),
    ("Open actions", "ACT-OPEN", "ACE", "median", ("rel", 0.40)),
    ("SCE test failures a month", "SCE-FAIL", "ACE", "mean", ("rel", 0.50)),
    ("MOCs open at month end", "MOC-OPEN", "ACE", "median", ("rel", 0.40)),
    ("TRIR (median)", "TRIR", "ACE", "median", ("rel", 0.50)),
]


def series(pack, kpi, site):
    p = os.path.join(ROOT, "packs", pack, "kpi", "history", kpi + ".csv")
    if not os.path.exists(p): return []
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    if site == "*":
        by = {}
        for r in rows:
            if r["site"] != "ACE" and r["value"]: by[r["month"]] = by.get(r["month"], 0) + float(r["value"])
        return [by[k] for k in sorted(by)]
    return [float(r["value"]) for r in rows if r["site"] == site and r["value"]]


def agg(vals, how):
    if not vals: return None
    return {"median": st.median, "mean": st.mean, "total": sum}[how](vals)


def process_table(pack):
    """Each process against its own design: volume, cycle time, closed by due date, busiest lane, open cases at the end."""
    import json, datetime as dt, glob, collections as C
    P = lambda x: dt.datetime.strptime(x, "%Y-%m-%d %H:%M")
    reg = os.path.join(ROOT, "packs", pack, "registers")
    cap = list(csv.DictReader(open(os.path.join(reg, "BPM-CAP-001.csv"), encoding="utf-8-sig")))
    out = ["| Process | Cases a year (design) | Median days (due) | Closed by due | Busiest lane (load) | Open at end | Result |", "|---|---:|---:|---:|---|---:|---|"]
    ok_n = 0; n = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "processes", "ACE-*.json"))):
        m = json.load(open(f, encoding="utf-8")); pid = m["id"]
        cf = os.path.join(reg, f"BPM-LOG-{pid}_cases.csv")
        if not os.path.exists(cf): continue
        cs = list(csv.DictReader(open(cf, encoding="utf-8-sig"))); ev = list(csv.DictReader(open(os.path.join(reg, f"BPM-LOG-{pid}_events.csv"), encoding="utf-8-sig")))
        sample = float(m["sim_defaults"].get("ledger_sample") or 1.0)
        pr = [r for r in csv.DictReader(open(os.path.join(ROOT, "sim", "params", "ace-baseline.csv"), encoding="utf-8")) if r["key"] == "ledger_sample" and r["site"] == pid]
        if pr:   # the share written to the ledger: every k-th simulated case
            k = max(1, round(sample / float(pr[0]["value"]))); sample = sample / k
        yr = [c for c in cs if "2024-01" <= c["opened"][:7] <= "2026-10"]
        per_year = len(yr) / sample / (34 / 12)
        design = m["sim_defaults"]["volume_per_year"]
        closed = [c for c in yr if c["closed"]]
        cyc = st.median([(P(c["closed"]) - P(c["opened"])).total_seconds() / 86400 for c in closed]) if closed else 0
        due_ok = [c for c in closed if c["closed"][:10] <= c["due"]] if closed and closed[0].get("due") else []
        share = len(due_ok) / len(closed) if closed else 0
        hrs = C.Counter()
        for e in ev:
            if "2024-01" <= e["started"][:7] <= "2026-10" and e["finished"]: hrs[e["lane"]] += (P(e["finished"]) - P(e["started"])).total_seconds() / 3600
        loads = {}
        for l, h in hrs.items():
            hw = sum(float(r["hours_per_week"]) for r in cap if r["process_id"] == pid and r["lane"] == l and (not r["end"] or r["end"] >= "2026-01-01"))
            if hw: loads[l] = h / sample / (34 * 4.33) / hw
        busiest = max(loads.items(), key=lambda x: x[1]) if loads else ("-", 0)
        open_end = sum(1 for c in cs if not c["closed"])
        due_days = m.get("due_days")
        ref = pid in ("ACE-MOC-PRS-001", "ACE-AIM-PRS-001")   # calibrated against the reference pack in the table above
        good = abs(per_year - design) <= 0.3 * design and busiest[1] <= 1.0 and (share >= 0.6 or ref)
        n += 1; ok_n += good
        out.append(f"| {pid} {m['title'][:38]} | {per_year:,.0f} ({design:,}) | {cyc:.1f} ({due_days if due_days else '-'}) | {100 * share:.0f}% | {busiest[0]} ({100 * busiest[1]:.0f}%) | {open_end} | {('pass (reference)' if ref else 'pass') if good else 'CHECK'} |")
    return f"\n## Processes against their own design\n\nVolume within ±30% of the model's design, no lane above 100% of its hours, at least 60% closed by their due date (MOC and Inspection are judged against the reference pack instead). {ok_n} of {n} pass.\n\n" + "\n".join(out) + "\n"


def main():
    pack = sys.argv[1] if len(sys.argv) > 1 else "ace-sim-baseline"
    ref = sys.argv[2] if len(sys.argv) > 2 else "ace-default"
    out = ["| Measure | Reference | Simulated | Accept | Result |", "|---|---:|---:|---|---|"]
    npass = 0
    for name, kpi, site, how, rule in CHECKS:
        ks = kpi if isinstance(kpi, list) else [kpi]
        def tot(pk):
            vs = [series(pk, k, site) for k in ks]
            if how == "total": return sum(agg(v, "total") or 0 for v in vs)
            return agg(vs[0], how)
        a, b = tot(ref), tot(pack)
        if rule[0] == "rel": ok = b is not None and abs(b - a) <= rule[1] * abs(a); acc = f"±{int(rule[1] * 100)}%"
        elif rule[0] == "abs": ok = b is not None and abs(b - a) <= rule[1]; acc = f"±{rule[1]}"
        else: ok = b is not None and rule[1] <= b <= rule[2]; acc = f"{rule[1]}–{rule[2]}"
        npass += ok
        out.append(f"| {name} | {a:,.1f} | {b:,.1f} | {acc} | {'pass' if ok else 'FAIL'} |")
    head = f"# Calibration: {pack} against {ref}\n\nONE Simulation Model Specification, section 12. {npass} of {len(CHECKS)} measures within range.\n\n"
    text = head + "\n".join(out) + "\n" + process_table(pack)
    print(text)
    tdir = os.path.join(ROOT, "packs", pack, "truth")
    if os.path.isdir(tdir): open(os.path.join(tdir, "calibration.md"), "w").write(text)


if __name__ == "__main__":
    main()
