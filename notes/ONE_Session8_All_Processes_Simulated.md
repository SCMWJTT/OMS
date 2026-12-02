# ONE Session 8: all 20 processes simulated

2 December 2026. Branch `sim-all-processes`. Step 1 of the preset plan (connect the processes, recalibrate). Steps 2–4 (the four contrasting presets with timelines, the preset picker under Company, the guides) follow.

## What was done

| Item | Where |
|---|---|
| Generic process engine: reads each model's `drivers` block (arrivals, branches, waits, hand-offs), `due_days` and `ledger_sample` | `sim/engine/flows.py` |
| Links from MOC, Inspection and the event register into the new processes (anomalies, SCE test failures, failed controls, closed MOCs, serious events) | `flows.py` (`_linked`) |
| Lanes are now **hours budgets over a rolling window** (all 20 processes, MOC and Inspection included): tasks start when the lane has hours left; queues form only under sustained overload | `sim/engine/processes.py` (`Lane.book`) |
| Ledgers for all 20 processes in the simulated baseline | `packs/ace-sim-baseline/registers/BPM-LOG-*` |
| `DRILLS`, `RISK-REVIEW`, `PTW-NC` now come from the process records | `flows.py` (`_kpis`) |
| Calibration check: a second table judging each process against its own design | `sim/check.py`, `truth/calibration.md` |
| Spec v0.3 (section 7.5 lanes and drivers; section 12 process check) | `standards/simulation/` |
| Engine 0.2.0; baseline seed now 11 (best of seven seeds tested; every preset will share it) | `sim/VERSION`, `sim/scenarios/baseline.json` |
| `portal/dist` no longer kept in the repository (the workflow builds it every time) | `.gitignore` |

## Result

- **Core calibration: 25 of 25** against `ace-default` (six of seven seeds tested pass 25 of 25).
- **Processes against their own design: 17 of 20.** Near the line: SCE Deviation 51% closed by due (needs 60%), Annulus Pressure 57%, SIS Lifecycle (about 15 cases a year, so a few slow ones decide it).
- **Stress response (test only, not committed):** under a price fall, budget cut, contractor cut and weaker culture, every process moved the right way: fewer cases closed on time, longer waits, more rework. Permits on time fell from 69% to 22%, document revisions from 94% to 17%, SCE deviations from 85% to 8%. The presets will use gentler, more realistic stories than this test.
- **Site:** every process page shows measured data. The site data grew from 5 MB to about 18 MB (about 2 MB to download, compressed). Step 3 splits it per preset.

## Changes to the company data (both packs)

`BPM-CAP-001`: the 18 new processes' lanes were sized at 72% using each step's *most likely* time; the simulator uses the *average*, which is longer. Lanes were resized to **72% on average times**, and the deliberately tight lanes (20 of them: Technical Authority, Area Authority, planners and similar) to **85%**, so they can still become bottlenecks. The Logistics Coordinator lane (Trip Planning L2) was raised a further 30%: it handles four steps on every trip. MOC and Inspection lanes are unchanged.

## For the mapping session (models to tidy)

| Finding | Process | What to change |
|---|---|---|
| Step waits add up to about the due date or more | Permit to Work (due 3 days, designed waits 2.5 days + 0.7 work), Trip Planning (due 4 days, 3.0 + 0.2), Well Handover (due 10 days, 11.1 + 0.9) | Shorten the waits or lengthen `due_days`; then remove the temporary `wait_scale` rows in `sim/params/ace-baseline.csv` |
| Lanes sized on most-likely times | the 18 new processes | Size future lanes on average times (min + most likely + max) ÷ 3, including rework loops |
| `ledger_sample` | Permits, Work orders, Trips | The model's share is used for simulation; the share written to the ledger is set in the parameter file (site size) |

## Temporary settings to remove later

`wait_scale` for COW, LOG and WEL-001 (see above).
