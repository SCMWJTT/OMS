#!/usr/bin/env python3
"""ONE simulator: runs one scenario and writes a data pack (ONE Simulation Model Specification v0.2).

  python3 sim/run.py --scenario sim/scenarios/baseline.json --pack ace-sim-baseline

Standard library only. The same parameters, market schedule, scenario (with its seed) and engine version always give the same pack."""
import argparse, datetime as dt, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from engine.world import World
from engine.util import months, ym
from engine import business, assets, processes, flows, controls, safety, production, finance, assurance, output


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:12]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default=os.path.join(HERE, "scenarios", "baseline.json"))
    ap.add_argument("--pack", default=None)
    ap.add_argument("--params", default=os.path.join(HERE, "params", "ace-baseline.csv"))
    ap.add_argument("--market", default=os.path.join(HERE, "params", "market-schedule.csv"))
    a = ap.parse_args()
    scn = json.load(open(a.scenario, encoding="utf-8"))
    pack = a.pack or scn.get("pack", "ace-sim")
    version = open(os.path.join(HERE, "VERSION")).read().strip()
    w = World(ROOT, a.params, a.market, scn)
    business.market_init(w); business.people_init(w); assets.init(w); processes.init(w); flows.init(w); controls.init(w)
    safety.init(w); production.init(w); finance.init(w); assurance.init(w)
    for m in months(w.warm, w.end):
        w.m = m; w.mstate = {}; w.rng.month = ym(m); w.rng._s = {k: v for k, v in w.rng._s.items() if k[1] in (ym(m), "init")}
        business.market_month(w)
        business.people_start(w)
        production.weather(w)
        assets.month(w)
        processes.moc_month(w)
        processes.aim_month(w)
        business.people_finish(w)
        controls.month(w)
        safety.plants_month(w)
        safety.month(w)
        safety.month_end_figures(w)
        production.month(w)
        flows.month(w)
        finance.month(w)
        assurance.month(w)
        assurance.objectives(w)
        ms = w.mstate
        w.monthly_state.append(dict(month=ym(m), oil_usd=ms["oil"], fx=ms["fx"], pressure=round(ms["pressure"], 1), load=round(ms.get("load", 1), 3),
                                    competence=round(ms.get("competence", 0), 1), fatigue=round(ms.get("fatigue", 0), 1), asset_condition=round(ms["cond_all"], 1),
                                    control_health=round(ms["health_all"], 1), backlog_weeks=round(ms.get("backlog_wk", 0), 2),
                                    culture=w.p("culture", site="HOF"), opex_ttd_m=round(ms["opex_tt"], 2)))
    info = dict(scenario=os.environ.get("SCENARIO") or os.path.relpath(a.scenario, ROOT), scenario_name=scn.get("name"), seed=w.seed, engine_version=version,
                parameters=os.path.relpath(a.params, ROOT), parameters_sha=sha(a.params), market=os.path.relpath(a.market, ROOT), market_sha=sha(a.market),
                period={"from": ym(w.start), "kpis_to": ym(w.kpi_end), "registers_to": w.end.isoformat()}, run_date=dt.date.today().isoformat())
    counts = output.write_pack(w, pack, info)
    print(f"Simulated pack '{pack}' from scenario '{scn.get('name')}' (seed {w.seed}, engine {version})")
    for k, v in counts.items(): print(f"  {k}: {v}")
    print(f"  events recorded: {sum(1 for e in w.events_rec if w.start <= e['date'] <= w.end)} of {sum(1 for e in w.events_true if w.start <= e['date'] <= w.end)} that happened")


if __name__ == "__main__":
    main()
