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

| Pack | Preset | Made by | What it shows |
|---|---|---|---|
| `ace-sim-baseline` | **Steady operator** (default) | Simulated, `sim/scenarios/baseline.json` | ACE as it is: a steady operator with ordinary problems and one serious warning, the Pommerac A corrosion that ends in a pinhole leak (July 2026) |
| `ace-drifting` | **Drifting into failure** | `sim/scenarios/drifting.json` | Efficiency drive, fewer contractors, training and reporting culture slipping, plant ageing, lighter audits; the corroded line fails as a Tier 1 release (June 2026) |
| `ace-recovery` | **Recovery after an incident** | `sim/scenarios/recovery.json` | A fire at K-2301 (February 2025), then a safety reset; the corrosion is found early and never leaks |
| `ace-cost-cutting` | **Cost-cutting year** | `sim/scenarios/cost-cutting.json` | Oil at US$62, budget cut 22%, contractors released, helicopters and training cut; costs fall while queues and deferrals grow; the leak comes earlier (May 2026) |
| `ace-growth` | **Growth** | `sim/scenarios/growth.json` | Four infill wells and two land wells, a rig and drilling crews for 15 months, same staff; production up, strain in permits, trips, pre-qualification and competence |
| `ace-default` | Reference (not a preset) | Hand-built, November 2026 | The original ACE history; only MOC and Inspection have process data. Kept as the calibration reference |

All five presets share the seed (42), the company and ACE's history to the end of 2024, then diverge. Simulated packs also have `timeline/` (moments and briefs, ONE Data Standard Part G) and `truth/` (answer key, not shown on the site).

## Download

Each build also writes the active pack as one zip file, published with the site at `oms.cynmark.app/packs/<pack>.zip`. A zip unpacked into `packs/` is a pack the site can run on.
