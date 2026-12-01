# sim/ — the ONE simulator

Writes **data packs** (`packs/<pack>/`) by simulating ACE month by month from cause and effect, as set out in the **ONE Simulation Model Specification** (`standards/simulation/`). The portal reads a simulated pack exactly as it reads `ace-default`.

## Run it (no terminal needed)

GitHub > **Actions** > **Run simulation** > **Run workflow**. Choose a scenario file and a pack name. The run opens a pull request with the new pack and its calibration table. To show a pack on the site, merge the pull request, then change the name in `one.config.json`.

## What is here

| File | What it is |
|---|---|
| `params/ace-baseline.csv` | Every number the model uses, with unit, basis and source. Edit in Excel, save as CSV UTF-8 |
| `params/market-schedule.csv` | Oil price, gas price and TT$ per US$, one row per month (2023–2026) |
| `scenarios/baseline.json` | ACE's own 2024–2026 with its storylines (PL-101, alarm flood, meter error, K-2301, SOU-15, storm, boat transfer) and the real process improvements |
| `engine/` | The model, one file per part of the spec (business, assets, processes, controls, safety, production, finance, assurance, output) |
| `run.py` | Runs a scenario and writes the pack |
| `check.py` | Compares a pack with `ace-default` (spec section 12) and writes `truth/calibration.md` |
| `VERSION` | Engine version, recorded in every pack |

## A pack's answer key

Every simulated pack has `truth/` (not shown on the site): `run.json` (inputs and checksums), `plants.csv` (every scenario change and storyline beat, what it should cause and where ONE should show it), `state.csv` (the hidden true state each month), `true_kpis/` (figures before under-reporting) and `calibration.md`.

## Reproducible

Same parameters, market schedule, scenario (with its seed) and engine version give the same pack, byte for byte. Python 3 standard library only.

For people who use a terminal: `python3 sim/run.py --scenario sim/scenarios/baseline.json --pack ace-sim-baseline` then `python3 sim/check.py ace-sim-baseline`.
