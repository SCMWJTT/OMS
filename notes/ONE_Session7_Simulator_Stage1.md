# ONE Session 7: simulator stage 1

1 December 2026. Branch `sim-stage1`.

## Decisions recorded (spec v0.2)

| Question | Decision |
|---|---|
| Period | Replay 2024–2026 as alternative histories of ACE's own years |
| People list | Fixed; restructuring or hiring needs show as data (`STAFF-GAP`, contractor hours, overtime, uncovered critical roles) |
| Money | TT$ for local costs, US$ for US$-priced items and revenue, monthly exchange-rate schedule |
| Storylines | Kept, as scenario changes and disclosed plants |
| Finance depth | Operating cost by category |

## What was built

| Item | Where |
|---|---|
| Spec revised to v0.2 (decisions, market schedule, people rule, currencies, Python, stage 1 scope) | `standards/simulation/ONE_Simulation_Model_Specification.md` |
| Simulator engine, Python standard library, one file per spec part | `sim/engine/` |
| Parameter register (about 200 rows, each with unit, basis and source) | `sim/params/ace-baseline.csv` |
| Market schedule: oil, gas, TT$ per US$ by month | `sim/params/market-schedule.csv` |
| Baseline scenario: ACE storylines and the real process improvements | `sim/scenarios/baseline.json` |
| Runner and calibration check | `sim/run.py`, `sim/check.py` |
| First simulated pack, with its answer key | `packs/ace-sim-baseline/` (`truth/`) |
| "Run simulation" button (Actions tab): runs a scenario, checks it, opens a pull request with the pack | `.github/workflows/simulate.yml` |

## How the model works (short)

Every month: market and budget pressure → people and absence → maintenance demand against fixed capacity (overtime, then contractors, then deferral) → asset condition and failures → MOC and inspection cases flow through the process models, with each lane booking its own hours (queues form where a lane is short, such as the Technical Authority) → control health → events drawn from rates that rise with weak controls, poor condition, low competence and fatigue → production, flaring, logistics → operating cost by category in TT$ and US$ → audits, actions, documents → KPIs. The reporting layer under-records near misses and first aid cases when the culture is weak.

## Checks

- **Calibration:** 25 of 25 measures within range against `ace-default` (seed 2024). Five other seeds: 25, 25, 24, 25, 25 (the misses are rare events: recordables or Tier 2 counts).
- **Reproducible:** a re-run gives byte-identical files.
- **Cause and effect (stress test, not committed):** an oil-price fall, a 20% budget cut, contractor cuts and a weakening culture from 2025 gave PM compliance 90% → 75%, backlog 3.9 → 5.1 weeks, a staffing gap of about 5 FTE, asset condition 79 → 71, overdue actions doubled, Tier 2 events and spills up, TRIR up, while recorded near misses stayed flat (the culture trap).
- **Portal:** built on the simulated pack with no problems (61 KPIs, 28 registers); home, KPIs, KPI pages and both process pages open.

## Known limits of stage 1

- News and highlights are empty in simulated packs (news writer is stage 5).
- The CI register is copied from `ace-default`, so its MOC and event references point at `ace-default` IDs (CI module is stage 5).
- Late entries and corrections in the reporting layer come in stage 2.
- "Annual objectives on track" now comes from the objective-linked targets on the year to date. It runs lower in the simulated pack (median about 42%) than in `ace-default` (about 70%), because the 2026 targets are ambitious (TRIR under 0.5, lifting cost under US$24, training at least 95%, zero overdue SCE items) and a company run by cause and effect misses several of them.
- The process models are unchanged; step waiting times are calibrated in the parameter file (`step_wait_h`), not in the models.

## To see the simulated pack on the site

Change `one.config.json` to `{ "active_pack": "ace-sim-baseline" }` (edit it on GitHub and commit). Change it back to return to `ace-default`. A pack picker on the site is part of stage 2.

## Next (stage 2)

Scenario library (steady operator, drifting into failure, recovery after an incident, cost-cutting year, growth, hurricane season), a pack picker on the site, late entries and corrections in the reporting layer.
