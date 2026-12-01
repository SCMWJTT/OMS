# packs/ — the data layer

A **data pack** is one complete reality for the company: everything that changes when the company's story changes. The documents, standards, process models and the company itself (people, roles, sites) stay the same in every pack.

`one.config.json` at the top of the repository names the **active pack**. The portal is built from that pack only. Change the name, push, and the site rebuilds on the other pack.

```json
{ "active_pack": "ace-default" }
```

## Inside a pack

| Folder or file | What it holds | Rules |
|---|---|---|
| `pack.json` | What the pack is: name, company, period, how it was made (hand-built or simulated), seed and engine version for simulated packs | This file |
| `registers/` | Risks and their history, controls and their health, SCEs, assets, events and actions, MOCs, documents read, objectives, process ledgers, capacity, scenario log, value assumptions, CI | `registers/README.md`, ONE Protocol (register definitions), ONE Process Data Requirement |
| `kpi/` | `kpis.csv`, `targets.csv`, `history/<KPI-ID>.csv` | ONE Data Standard Part A |
| `highlights/` | One Markdown file per highlight, pictures in `images/` | ONE Data Standard Part B |
| `news/` | Stories in Markdown or Word, pictures in `images/` | ONE Data Standard Part D |

Every pack has exactly this shape, so the portal reads any pack the same way.

## The packs

| Pack | Made by | What it shows |
|---|---|---|
| `ace-default` | Hand-built (seeded scripts, November 2026) | The ACE history the site has run on since November 2026, January 2024 to November 2026, including the Pommerac A pipeline (PL-101) storyline |
| `ace-sim-baseline` | Simulated (`sim/scenarios/baseline.json`, seed 2024, engine 0.1.0) | The same years rebuilt by the simulator from cause and effect, with the same storylines. Passes all 25 calibration checks against `ace-default`. Adds `STAFF-GAP` (workload above staffed capacity) and `FIN-REG-001` (operating cost by category, in TT$ and US$). No news or highlights yet (simulation stage 5) |

Simulated packs are written here by the simulator (`sim/`, GitHub Actions > Run simulation), in the same shape, and never overwrite `ace-default`. A simulated pack also has `truth/`, its answer key, which the site does not read.

## Download

Each build also writes the active pack as one zip file, published with the site at `oms.cynmark.app/packs/<pack>.zip`. A zip unpacked into `packs/` is a pack the site can run on.
