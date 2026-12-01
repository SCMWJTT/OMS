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
    text = head + "\n".join(out) + "\n"
    print(text)
    tdir = os.path.join(ROOT, "packs", pack, "truth")
    if os.path.isdir(tdir): open(os.path.join(tdir, "calibration.md"), "w").write(text)


if __name__ == "__main__":
    main()
