# ONE Session 6: data packs and the layer partition

1 December 2026. Branch `data-packs`.

## Why

ONE is moving to a model where the OMS framework stays fixed and the company's reality can be swapped: the hand-built ACE history today, simulated histories later (for example a steady operator against a company drifting into failure). This session makes that possible without changing what the site shows.

## What was done

| Item | Where |
|---|---|
| Repository partitioned into five layers (framework, documents, company, data, portal), described at the top level | `README.md` |
| **Data packs**: everything that changes between realities moved, unchanged, into one pack folder | `packs/ace-default/` |
| `registers/` → `packs/ace-default/registers/` (all registers, process ledgers, capacity, scenario log, value assumptions, CI) | |
| `data/kpi/` → `packs/ace-default/kpi/`, `data/highlights/` → `packs/ace-default/highlights/` | |
| `company/news/` → `packs/ace-default/news/` (news is data: it changes with the reality; the company layer keeps only fixed facts) | |
| Pack description file: name, period, how it was made, seed and engine version (blank for the hand-built pack) | `packs/ace-default/pack.json` |
| Active pack setting | `one.config.json` |
| Pack guide | `packs/README.md` |
| Build reads the active pack; reports it; writes the pack as a zip with the site (`/packs/ace-default.zip`, not committed) | `portal/build/build.js`, `portal/build/packs.js`, `.gitignore` |
| Page notes ("drawn from …") show the pack path | `portal/src/app.js`, `engage.js`, `process.js` |
| Ledger tools write into the active pack | `processes/tools/build_ledgers.py`, `enrich_ledgers.py` |
| Workflow rebuilds on `packs/**` and `one.config.json` | `.github/workflows/portal.yml` |
| Paths updated in the Data Standard (section 2 rewritten), Process Data Requirement, news template, portal, processes and protocol READMEs | |
| Pre-split Excel register snapshot moved out of the data layer | `superseded/ACE_Registers_and_Performance_2024-2026.xlsx` |
| `data/` folder removed (empty) | |

## Checks

- Built the portal on `main` and on this branch: `one-data.json` is identical apart from the new `pack` entry; same 60 KPIs, 4,216 rows, 6 highlights, 10 stories, 27 registers, same pictures.
- Home, KPIs, News and the Inspection process page open in a headless browser and show the new paths.
- `build_ledgers.py` run against the pack regenerates the ledgers byte-for-byte.

## Left as they are

- `protocol/one-protocol.json` register `file` paths (`registers/…`) are now read inside the active pack, so they did not need changing.
- `processes/maps/*.map.json` `file` entries are pack-relative for the same reason.
- Controlled document `finals/ACE-DOC-STD-002_Rev02_Draft_Publishing_Standard.md` still mentions `registers/`; update at its next revision.
- Old tools in `notes/` keep their old paths (historical).

## Next

1. **Simulation model specification** (plain-language standard: drivers, rules, parameters with basis and source; processes at the centre; finance, assets, people, safety modules).
2. Split fixed company facts out of the registers (asset, risk and control lists into the company layer; ratings, health and events stay in the pack) when the simulator needs it.
3. Simulator in `sim/`, writing new packs in this shape; rebuild `ace-default` through it as the baseline.
4. Process findings layer, chart catalogue, playback viewer, answer key, news writer.
