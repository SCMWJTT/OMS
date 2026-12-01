# Brief for the process-mapping session: what the simulator needs from each process

1 December 2026. Read this before mapping the remaining 17 processes in `BPM-REG-001`. It explains what the simulator (Session 7, `sim/`) reads from a process model, what it writes back, and what each map must include so that ONE can show **how the same process behaves differently in each data pack**.

## 1 The rule: maps are fixed, packs differ

- A process model (`processes/<id>.json`) and its map (`processes/maps/<id>.map.json`) are part of the **framework**. The simulator never changes them.
- What differs between packs is the **record of work** flowing through the process: the ledgers in `packs/<pack>/registers/`. The process pages read the active pack's ledger and measure it against the model's targets.
- So "showing the difference and the learning" means: same map, different flow. Waits, rework, deferrals, bottlenecks, trips and value change with the reality. The map must be built so those differences have somewhere to show: steps with targets, value tags, wait reasons and branches that matter.

## 2 Was anything changed in what already existed?

**The models and maps: nothing changed.** `ACE-MOC-PRS-001` and `ACE-AIM-PRS-001` are exactly as Session 3 left them.

**The data files: same shapes, new home, new values.**

| Item | Before | Now |
|---|---|---|
| Ledgers `BPM-LOG-<id>_cases.csv` / `_events.csv` | `registers/` | `packs/<pack>/registers/` (same columns, same file names) |
| Capacity `BPM-CAP-001` | `registers/` | in each pack, copied unchanged (company fact) |
| Scenario log `BPM-SCN-001` | hand-written | hand-written in `ace-default`; in simulated packs written from the scenario file (`"scn"` entries in `sim/scenarios/*.json`) |
| Value assumptions `BPM-VAL-001` | `registers/` | in each pack, copied unchanged |
| CI register `CI-REG-001` | `registers/` | copied from `ace-default` into simulated packs for now (its MOC and event references point at `ace-default` IDs until the simulator's CI module, stage 5) |

**What the simulator does differently from the hand-built ledgers** (worth knowing when comparing):

- Case IDs are numbered afresh in each pack (`MOC-2025-046` is a different change in each pack).
- Each lane **books its own hours**: `BPM-CAP-001` is treated as the hours a lane has for the process each week, so queues ("resource" waits) form where a lane is short. In the simulated baseline the Technical Authority lane (MOC S04) runs at about 90% and is the bottleneck, as in the hand-built data.
- Step waiting times are calibrated in the simulator's parameter file (`step_wait_h` in `sim/params/ace-baseline.csv`), **not** in the models. A model's `sim.wait_h` is the default when no calibration exists.
- Offshore inspections are bundled into platform campaigns from Rev 02 (June 2025), and campaign scope is planned ahead (items are pulled forward).
- "Inspections completed against plan" counts an inspection as done if it was done by the end of the month it was due (or of the month an approved deferral moved it to).

## 3 What the simulator reads from a model (the contract)

Keep these fields and IDs stable. The ledgers, the simulator and the portal all key on them.

| Field | Used for | Must have |
|---|---|---|
| `id`, `ledger` | file names `BPM-LOG-<id>_cases/_events.csv` | the process ID from `BPM-REG-001` |
| `lanes[]`: `id`, `role`, `role_id` | lane capacity (matched to `BPM-CAP-001` rows by process and lane); lane absence | a `role_id` that exists in `company/org/roles.csv` |
| `steps[]`: `id`, `type` (`start`, `task`, `xor`, `end`), `lane`, `next` | the route a case takes | exactly one `start`; every route ends at an `end` |
| `steps[].branches[]`: `label`, `p`, `to`, optional `loop: "rework"` and `reason` | decisions; rework loops are flagged in the ledger | branch shares that add to 1 |
| `steps[].sim`: `dur_h` [min, most likely, max], optional `wait_h`, `cost_role` | work time and default waiting time; costing | for every task and decision step |
| `steps[].value` (`VA`, `BVA`, `NVA`) and `target_days` | waste and value views; drift from target | for every task and decision step |
| `sim_defaults.volume_per_year` | expected number of cases | a believable annual volume for ACE |
| `kpis[]` with `measure`, `threshold`, `better` | process measures on the page | at least a cycle-time measure and one quality measure |

New lanes also need **rows in `BPM-CAP-001`**: hours per week for that process and lane, the people, and start and end dates. Without them the simulator assumes a nominal 10 hours a week.

Wait and rework reason codes must come from the ONE Icon Standard list already used in the ledgers: `resource`, `information`, `approval`, `transport`, `weather`, `batch`, `window`, `permit`, `parts` (waits); `incomplete`, `information`, `weather`, `permit`, `parts` (rework).

## 4 What each new map should add for the simulator: a `drivers` block

The simulator has hand-written rules for MOC and Inspection (for example: deferrals rise with budget pressure and overload; anomalies rise as asset condition falls). Writing such rules by hand for 17 more processes is slow and hides the logic in code. Instead, each new model should carry a small **`drivers`** block, data only, that says how the process connects to the rest of the business. The simulator will read it generically.

```json
"drivers": {
  "arrivals": { "source": "rate", "per_month": 12, "plus": ["anomaly from ACE-AIM-PRS-001:S11"] },
  "branches": {
    "S03": { "label": "Needs deferral", "rises_with": ["budget_pressure", "workload"] },
    "S07": { "label": "Rework", "rises_with": ["low_competence", "workload"] }
  },
  "waits": { "S06": { "reason": "transport", "rises_with": ["weather"] } },
  "outcomes": { "S11:Anomaly found": ["asset repaired", "may raise MOC"] },
  "feeds": ["KPI:PTW-ISSUED", "register:INC-REG-001_actions"]
}
```

Plain words are fine for the first pass. The simulator session will turn them into rules, and the **state drivers** it already has are:

`budget_pressure`, `workload` (demand ÷ capacity), `absence`, `low_competence`, `fatigue`, `culture` (low), `asset_condition` (low), `control_health` (low), `weather` (rainy season, storms), `campaigns`, plus any scenario lever.

**Arrival sources** to use: a fixed rate; the asset or SCE plan (like inspections); events (an incident starts an investigation); another process's outcome (an inspection anomaly starts Anomaly Management; an MOC starts a document change); maintenance hours (permits).

## 5 The learning each pack should show: name it per process

For each process, the map session should write down **where the difference will show** under each scenario. That list becomes part of each pack's answer key (`truth/plants.csv`) and the write-up of the presets. A starting table:

| Scenario | What should show in the processes |
|---|---|
| Steady operator | Flows near target; small, short queues; few deferrals; rework low; CI items closing |
| Drifting into failure | Deferrals creep up (Inspection S03/S04, SCE Deviation); TA and planner queues lengthen; rework rises; actions overdue; Anomaly Management backlog grows; reporting falls (fewer near misses in Incident Reporting) |
| Recovery after an incident | Incident Investigation volume and actions spike, then fall; MOC volume up; CI items raised and verified; flows return to target over months |
| Cost-cutting year | Contractor lanes short; Permit to Work and maintenance queues; trips bundled harder; deferrals approved with weaker safeguards |
| Growth (new field, more contractors) | Volumes up across Permit to Work, Offshore Trip Planning, MOC; competence dilution shows as rework; capacity gaps in lanes |

## 6 Order of work after the maps are done

1. **Simulator session:** read the `drivers` blocks, wire the 17 processes in, recalibrate (the 25 checks must still pass) and regenerate `ace-sim-baseline`.
2. **Decide what `ace-default` becomes.** The hand-built pack has ledgers for only 2 processes. Either generate the new ledgers for it too, or make the simulated baseline the default and keep `ace-default` as a historical reference. (Recommended: the simulated baseline becomes the default.)
3. **Build the five scenario packs** as finished presets with their write-ups.
4. **Preset picker on the site.** All presets are built into the site; a visitor switches between them; `one.config.json` only sets which one opens first.
5. **Process findings layer** (spec stage 3): bottlenecks, waits, rework, waste, drift from target, found automatically from any pack's ledgers.

## 7 Files to look at

- `standards/simulation/ONE_Simulation_Model_Specification.md`: the model (section 7.5 is processes)
- `standards/process-data/ONE_Process_Data_Requirement.md`: ledger columns
- `processes/ACE-AIM-PRS-001.json`, `processes/ACE-MOC-PRS-001.json`: the two worked models
- `sim/engine/processes.py`: how cases flow (lane booking, waits, branches, holds, campaigns)
- `sim/params/ace-baseline.csv`: calibrated waiting times (`step_wait_h`), `lane_headroom`
- `packs/ace-sim-baseline/registers/BPM-LOG-*`: example simulated ledgers
