# ONE Simulation Model Specification

**Version 0.4 · 2 December 2026 · Owner: Cynmark Systems Limited (ONE)**

*v0.2 recorded the review decisions of 1 December 2026 (section 15). v0.3 (2 December 2026) adds all 20 processes: lanes as hours budgets, and the processes described by their model's `drivers` block (section 7.5). The calibration check now also judges each process against its own design (section 12). v0.4 adds the timeline (7.12), common random numbers (each module draws from a fresh stream per month, so presets differ by their scenario, not by luck) and lanes that can stretch 20% before work queues.*

How ONE simulates a company's year (or any period) so that every register, KPI, process ledger, highlight and news story in a data pack comes from one consistent chain of cause and effect. The simulator writes **data packs** (`packs/<pack>/`, see `packs/README.md`) in exactly the shape the ONE Data Standard and the ONE Process Data Requirement already define. The portal does not know or care whether a pack was simulated.

This document is the model. The code follows it. If the two disagree, the document is right and the code is fixed, or the document is revised first.

---

## 1 Purpose

1. **Demonstrate ONE.** Show a client the same company living different realities (steady, drifting into failure, recovering, cutting costs, growing), and show that ONE tells them apart.
2. **Test ONE.** Every simulated pack carries an **answer key**: what was planted and when. A check compares it with what ONE's dashboards, watch lists and process findings actually flagged, and how late.
3. **Make the data layer transportable.** A real company fills the same files from its own systems. The simulator is a stand-in for those systems, not a different format.

## 2 Principles

| # | Principle | What it means in practice |
|---|---|---|
| P1 | **Cause before number** | No KPI is drawn directly. KPIs are counted or calculated from simulated work, events and money, the same way a real company would calculate them. |
| P2 | **Processes at the centre** | Work flows through the process models (`processes/*.json`), which are drawn from the policies and standards. Most of what happens in the company is a case passing through a process. |
| P3 | **The framework never changes between packs** | Documents, standards, process models, the company (people, roles, sites) are fixed. Only the reality changes. |
| P4 | **True state and reported state are different** | The model keeps the company's true condition and, separately, what its systems record. ONE only sees what is recorded. Under-reporting and late data are part of the model. |
| P5 | **Every number can be explained** | Every rule is written here in plain language with its formula; every parameter has a value, unit, basis and source. |
| P6 | **Reproducible** | The same parameters, scenario, seed and engine version always give an identical pack. |
| P7 | **Internal data only on display** | Calibration uses public ranges, but the site shows only the company's own figures and targets (as agreed for ONE). |
| P8 | **Simple first** | Each rule starts as the simplest version that behaves believably. Detail is added only when a pack looks wrong without it. |

## 3 What a run is

A **run** produces one pack. It is fixed by four inputs:

| Input | File | What it holds |
|---|---|---|
| Parameters | `sim/params/<name>.csv` | Every number the model uses (section 13). The baseline file is `ace-baseline.csv`. |
| Market schedule | `sim/params/market-schedule.csv` | One row per month: oil price (US$/bbl), gas price (US$/MMBtu) and the exchange rate (TT$ per US$). Edit it in Excel to change the economy. |
| Scenario | `sim/scenarios/<name>.json` | Dated changes to parameters and one-off events (section 9). An empty scenario gives the baseline company. |
| Seed | in the scenario file | One whole number. Changes the luck, not the rules. |
| Engine version | `sim/VERSION` | The version of the code that implements this document. |

**Period.** Simulated packs **replay ACE's own years**: January 2024 to 23 November 2026 (the demo's "today"), the same period as `ace-default`. Each pack is an alternative history of the same company over the same years, so packs can be compared month by month. Monthly KPIs run to the last closed month (October 2026); registers and ledgers run to 23 November 2026. Going beyond 2026 is out of scope for now.

**Warm-up.** 2023 is simulated first so that backlogs, open cases and rolling figures start from believable levels. Only cases still open on 1 January 2024 (and process cases opened from October 2023) are written to the pack.

**Time step.** The business moves **monthly** (production, money, people, rates). Process cases and events are placed on **days and hours** inside each month, because the process ledgers need timestamps.

**Order inside each month** (fixed, so results are reproducible):

1. Apply scenario changes dated this month
2. Market and budget (prices, budget pressure)
3. People (leavers, hires, vacancies, overtime, training)
4. Work demand and capacity (maintenance, inspection, MOC and other process cases)
5. Process flow (cases move through steps; waits, rework, completions)
6. Asset condition and control health
7. Events (draw incidents and their consequences)
8. Production and environment (volumes, downtime, deferrals, flaring, spills)
9. Finance (revenue, costs, budget against actual)
10. Assurance, risk re-rating, documents, CI
11. Reporting layer (what the systems record)
12. Write the month's rows; list newsworthy moments

## 4 The model at a glance

```
   Market (oil and gas price, FX)            Scenario (dated changes, one-off events)
            │                                          │
            ▼                                          ▼
   Budget pressure ──► People (vacancies, overtime, competence)
            │                     │
            ▼                     ▼
   Work demand  ──►  PROCESSES (cases through steps, limited by lane capacity)
            │                     │
            ▼                     ▼
   Backlog, overdue work ──► Asset condition ──► Control health
                                                     │
                                                     ▼
                                    Events (near miss … Tier 1, spills)
                                                     │
                              ┌──────────────────────┼──────────────────────┐
                              ▼                      ▼                      ▼
                      Production lost         Cost of events          Risk re-rated,
                      (deferrals)             and repairs             actions, MOCs, CI
                              │                      │
                              └──────────► Finance ◄─┘
                                              │
                                              ▼
                          Reporting layer (what the systems record) ──► data pack
```

The loops that make a run believable:

- **Cost loop.** Price falls → budget pressure → maintenance and inspection deferred → backlog → condition and control health fall → more events → downtime and repair cost → more budget pressure.
- **People loop.** Vacancy or leaver → lane capacity falls → waits grow, rework grows → overtime → fatigue and attrition → more vacancies.
- **Learning loop.** Events and audit findings → actions and CI items → process or parameter improved → fewer events. This loop is what a working OMS strengthens.

## 5 The company the model runs on

The model reads the fixed company layer and the document layer. It does not invent structure.

| Model object | Taken from |
|---|---|
| Sites (HOF, PLB, PAP, CHB, SAP, CPF, LND, RIG) | `company/org/sites.csv` |
| People, roles, grades, sites, reporting lines | `company/ACE_People.csv`, `company/org/roles.csv` |
| Assets, criticality, SCE flag | `AIM-REG-002` (asset list), `AIM-REG-001` (SCE list) |
| Risks, threats, controls, owners | `RSK-REG-001`, `RSK-REG-002` (definitions only) |
| Processes, steps, lanes, step targets, value tags (VA / BVA / NVA) | `processes/*.json` |
| KPI definitions and targets | `kpi/kpis.csv`, `kpi/targets.csv` |
| Value assumptions (rates, prices, logistics costs) | `BPM-VAL-001` |

Until the fixed lists are split out of the pack (see Session 6 note), the simulator reads them from `packs/ace-default/registers/` and writes them unchanged into every new pack.

## 6 The true state

The true state is a small set of **condition variables**. They are never shown directly. Everything shown is produced from them.

| Variable | Kept for | Scale | Meaning |
|---|---|---|---|
| `cond` | each asset | 0–100 | Physical condition. 100 is as new. Falls with age and use, rises with maintenance and repair. |
| `health` | each control | 0–100 | How likely the control is to work on demand. Maps to the register's health words (section 7.7). |
| `staff` | each role | people | People actually in post (headcount minus vacancies and absences). |
| `competence` | each role | 0–100 | Share of people in post who are trained and assessed for the role. |
| `fatigue` | each site | 0–100 | Rises with overtime and campaigns, falls with time. |
| `culture` | company and each site | 0–100 | Willingness to report, stop work and follow procedures. Moves slowly. |
| `pressure` | company | 0–100 | Budget pressure: how hard managers are pushed to cut spend this month. |
| `backlog` | each work type and site | hours | Work due but not done. |

**Starting values** for ACE come from the baseline parameters (section 13) and are tuned so the warm-up reproduces the levels in `ace-default` (section 12).

## 7 The modules

Each module is written as: what it does, the rule in words, the formula, and what it writes. Symbols in formulas are parameters from section 13 unless defined in the line.

### 7.1 Market and budget

**Prices and exchange rate.** Oil price (US$/bbl), gas price (US$/MMBtu) and the exchange rate (TT$ per US$) are read month by month from the **market schedule** (`sim/params/market-schedule.csv`). The baseline schedule holds ACE's planning prices with gentle movement, and an exchange rate of about 6.78 to 6.80 (the managed TT dollar). A scenario can override any month, for example a 30% oil price fall, or a weaker TT dollar in a depressed market. A new schedule can also be generated with a random walk:

> price(m) = price(m−1) × (1 + drift + volatility × random normal)

**Budget.** The annual operating budget is set in January from the planned production and the planned price:

> budget(year) = plan_opex_per_boe × planned_boe(year) × (1 + contingency)

**Budget pressure.** Each month:

> pressure = clamp( k_price × (1 − price ÷ budget_price) + k_overrun × (year-to-date actual ÷ year-to-date budget − 1) , 0 , 100 )

Pressure is what drives deferrals (7.3). A scenario can also impose a cut directly ("operating budget −20% from April").

**Writes:** nothing directly; feeds finance (7.10) and work decisions (7.3).

### 7.2 People

**The staff list is fixed.** The simulator never adds or removes people from `company/ACE_People.csv` (decision of 1 December 2026). In reality a downturn brings restructuring and a boom brings hiring. Here those pressures are **shown as a need in the data**, not acted out in the staff list:

- **Staffing gap** (`STAFF-GAP`, FTE): the workload that the fixed staff could not cover in normal hours that month, after overtime, converted to full-time equivalents.
- **Contractor hours** rise to cover part of the gap, as far as the budget allows.
- **Overtime** absorbs part of the gap up to `ot_cap`.

**Absence.** Capacity still varies: each month each person loses hours to leave, sickness and training (`absence_share`, higher in the August and December holiday months). A scenario can take a role out for months (`role_absent`: long-term sickness, secondment or an unfilled post that already exists in the list).

**Critical roles uncovered** (`VAC-CRIT`): critical roles with nobody available and no cover arranged for most of the month. They are drawn from absence, plus any `role_absent` changes.

**Lane capacity** for each process lane is the hours in `BPM-CAP-001` (company fact, copied unchanged), reduced by the absence of the roles it names.

**Overtime.** When demand on a role exceeds its available hours, the excess is worked as overtime up to `ot_cap`. The rest becomes backlog or waiting time, and counts towards the staffing gap.

**Competence.** Competence for safety-critical roles drifts down when refresher training slips (which it does under high workload and budget pressure) and recovers when training is done.

> training compliance = base − slip from workload and pressure, recovering at `train_recovery` a month

**Fatigue** rises with overtime and campaign work and falls back each month by `fatigue_recovery`.

**Writes:** `HRS-EMP`, `HRS-CON`, `STAFF-GAP` (new measure, added to the simulated pack's KPI list), `VAC-CRIT`, `TRAIN-COMP`, `COMP-SCR`. `BPM-CAP-001` is copied unchanged.

### 7.3 Work demand and the deferral decision

**Demand.** Every month generates work:

| Work type | Comes from |
|---|---|
| Preventive maintenance (PM) | Asset list and maintenance intervals |
| SCE tests and inspections | SCE list and test intervals (`AIM-REG-001`); inspection plan |
| Corrective maintenance (CM) | Failures found (7.4) |
| MOC cases | Change requests: base rate per site plus changes caused by events, projects and CI |
| Other process cases | One rule per mapped process, added as processes are mapped |

**Deferral decision.** When capacity or budget is short, work is deferred in this order: non-critical PM first, then critical PM, then inspections, and SCE work last. The chance of deferring an item:

> P(defer) = shortfall_share × (1 + d_pressure × pressure ÷ 100) × priority_factor

An approved deferral is recorded with an expiry and interim measure. An unapproved one is simply overdue. The share of deferrals that are properly approved falls as `culture` falls.

**Writes:** `PM-COMP`, `BACKLOG-WK`, `SCE-PLAN`, `SCE-DONE`, `SCE-OVERDUE`, `INSP-DONE`, `DEFERRALS`, `DEV-OPEN`.

### 7.4 Assets and integrity

**Degradation.** Each asset's condition falls every month:

> cond(m) = cond(m−1) − wear_rate(class) × age_factor × duty_factor

**Maintenance and inspection** restore condition when done on time; late or skipped work does not.

> after PM: cond = min(100, cond + pm_restore)  ·  after repair: cond = repair_level

**Failures.** The chance an asset fails in a month rises sharply as condition falls:

> P(fail) = base_fail(class) × exp( f_slope × (100 − cond) ÷ 100 )

A failure becomes corrective work. For SCEs, a failure found at test is an **SCE test failure**; a failure found on demand is a **barrier failure** that feeds the events module.

**Inspection findings.** An inspection reports the asset's condition with measurement error. Below `cond_threshold` it raises a finding, an action and possibly an MOC (as in the PL-101 story).

**Writes:** `SCE-FAIL`, SCE register status and last/next test dates, asset findings, corrective work, and events of type *SCE test failure* and *Inspection*.

### 7.5 Processes

The process models are **not changed** by the simulator. It only supplies the flow of cases through them.

**Arrivals.** Cases arrive on working days with a rate per process (7.3).

**Steps.** For each step a case reaches:

1. **Arrived**, the time the case reaches the step.
2. **Waits** until someone in the step's lane is free. The wait comes from the lane's queue. Extra waits come from named causes: transport (offshore), approvals, materials, information. Each wait gets a `wait_reason` code from the ONE Icon Standard.
3. **Started**, then **finished** after a work time drawn from the step's work-time range in the model, lengthened by low competence and high fatigue.
4. **Branch.** At a decision step, the branch is drawn from the model's branch shares, moved by the case's facts. For example, an inspection on an asset in poor condition is more likely to find something.
5. **Rework.** The chance of being sent back:

> P(rework) = base_rework(step) × (1 + r_comp × (100 − competence) ÷ 100) × (1 + r_load × load)

**Trips.** Offshore steps need a helicopter or boat trip, shared between cases when they are bundled into campaigns, so campaigns cut trips.

**Value.** Step time is costed with the loaded hourly rates in `BPM-VAL-001`. Time on steps tagged NVA counts as waste, and waiting time counts as waste.

**Writes:** `BPM-LOG-<process>_cases.csv` and `_events.csv` in the exact columns of the ONE Process Data Requirement; `BPM-CAP-001`; `MOC-REG-001` and its step history; `MOC-RAISED`, `MOC-OPEN`, `MOC-OVERDUE`.

**Process findings** (bottleneck, longest wait, rework loops, overloaded lanes, waste cost, drift from step targets) are worked out **from the ledgers** by ONE's findings layer, not by the simulator. That is the point: the simulator plants a cause, and ONE has to find it.

**Lanes as hours budgets (v0.3).** Each lane has the hours `BPM-CAP-001` gives it for the process. They are a budget over a rolling window, long enough to hold about ten of the lane's largest tasks (`lane_window_tasks`, at least `lane_window_days`). A task starts as soon as the lane has hours left in the window. People make time when work arrives, so a part-time lane is not slowed artificially. Queues ("resource" waits) form only when work keeps arriving faster than the lane's share of time: at normal load most tasks start at once, at 85% delays are occasional, and at 100% queues of weeks build up.

**Processes described by their `drivers` block (v0.3).** For every model except MOC and Inspection (which keep their own rules), the simulator reads the model itself:

| Model field | What the simulator does |
|---|---|
| `drivers.arrivals` | Cases from a rate, a plan, recorded events (Incident: every recorded event except audit findings; Operating Limits: IOW excursions and Tier 3; Annulus: well integrity events), maintenance hours (permits = the permits KPI), or another process's outcome (an inspection anomaly starts Anomaly Management; an SCE test failure starts an SCE Deviation; a failed control starts a Risk Review; a closed MOC may start a SIF change or a document revision; a serious event may bring an extra audit or drill). The rate for cases not tied to anything else is `arrival_rate` |
| `drivers.branches` | The named branch's share is multiplied by e^(k × sum of driver indices) and the others rescaled (k = `driver_k`) |
| `drivers.waits` | The step's waiting time is multiplied the same way, and carries the named reason |
| `drivers.outcomes` | Hand-offs to another process, with probabilities in the parameter file (`handoff_p`); hand-offs into the busy processes (permits, work orders, trips) are not added, as those have their own arrival rule |
| `sim_defaults.ledger_sample` | Share of cases simulated in detail for busy processes; `ledger_sample` in the parameter file sets the share written to the ledger (site size). KPIs keep the full count |
| `due_days` | Due date of a case with none of its own |

**State driver indices** (0 = the baseline company, 1 = noticeably worse, capped at −2 and 6): budget pressure ÷ 20; workload (demand ÷ capacity − 1) ÷ 0.1; absence above normal ÷ 0.05; competence below 88 ÷ 5; fatigue ÷ 20; culture below reference ÷ 10; asset condition below reference ÷ 5; control health below reference ÷ 5; weather 1 in the rainy season plus shut-in days; campaigns 1 while campaigns or a maintenance campaign run.

**Company measures from the process records:** drills done on time (`DRILLS`), risk reviews overdue (`RISK-REVIEW`), permit non-conformances (`PTW-NC`) and permits issued (`PTW-ISSUED`, which sets the permit arrivals) come from the process records, so the dashboards and the process pages tell the same story.

### 7.6 Events and safety

Events are drawn every month for each site from a **rate**, then given a severity.

**Rate** (expected events per month at a site):

> λ = base_rate(type, site) × exposure ÷ exposure_ref × M_controls × M_condition × M_competence × M_fatigue × M_activity × M_weather

Each multiplier is 1.0 in the baseline and rises above 1 when its driver worsens. For example:

> M_controls = 1 + m_ctrl × (100 − average health of the site's critical controls) ÷ 100

**Severity.** Personal-safety events follow a pyramid. Each event is one of near miss, first aid, medical treatment, restricted work or lost time, with shares from the parameters. The shares shift towards the severe end as controls weaken. Process safety events follow API RP 754 tiers: a loss of containment is Tier 1 or Tier 2 by the amount released and its consequence, and challenges to safety systems are Tier 3.

**Barrier logic.** A Tier 1 or Tier 2 event needs a threat to get past the controls on its risk's bow-tie. The chance of that is the product of each control's chance of failing (1 − health ÷ 100). That's how weak controls turn into serious events.

**Consequences** of each event: downtime (7.8), spill volume, repair cost, investigation and actions (7.9), and possibly an MOC.

**Writes:** `INC-REG-001_events.csv` and `_actions.csv`; `NEAR-MISS`, `FAC`, `MTC`, `RWC`, `LTI`, `TRIR`, `PSE-T1`, `PSE-T2`, `PSE-T3`, `STOP-WORK`, `IOW-EXC`, `ALARM-RATE`.

> TRIR = (MTC + RWC + LTI over 12 months) × 200,000 ÷ (employee + contractor hours over 12 months)

### 7.7 Controls and risk

**Control health** moves each month:

> health(m) = health(m−1) − decay × (1 + overdue_tests + linked_backlog) + restore × (tests passed this month)

It is written to the register in the words the Controls Register already uses:

| Health value | Register word |
|---|---|
| 70–100 | Effective |
| 40–69 | Degraded |
| below 40 | Failed |
| no test in the interval | Not tested |

**Risk re-rating.** Each quarter, and after any event linked to the risk, its likelihood is re-assessed from the health of its controls and its recent events, on the ACE risk matrix (likelihood A to E, consequence 1 to 5). The consequence does not change unless the asset or process changes.

**Writes:** `RSK-REG-002_health.csv`, `RSK-REG-002.csv` (current health), `RSK-REG-001_history.csv` and current ratings, and `RISK-REVIEW`.

### 7.8 Production and environment

**Base production** per site follows a decline curve with new wells and workovers added by the plan or the scenario:

> base_oil(site, m) = base_oil(site, m−1) × (1 − decline(site) ÷ 12) + additions

**Downtime** comes from events (14 days for a loss of containment, from `BPM-VAL-001`), failures of production-critical assets, weather shut-ins and planned turnarounds.

> actual = base × (1 − downtime_days ÷ days_in_month) − deferred_by_constraints  ·  production efficiency = actual ÷ (actual + deferred)

**Gas** follows the same pattern and is checked against the Gas Buyer contract quantity. Compressor downtime raises **flaring**.

**Environment.** Spills come from loss-of-containment events. GHG = combustion and flaring factors × volumes. Oil-in-water drifts with separator condition.

**Writes:** `PROD-OIL` (by site), `PROD-GAS`, `GAS-DCQ`, `PROD-EFF`, `DEFER-OIL`, `ALLOC-IMB`, `FLARE`, `GHG`, `OIW`, `SPILL-N`, `SPILL-BBL`, `BOAT-TRIPS`, `HELI`.

### 7.9 Assurance, actions and documents

**Audits** follow the assurance plan. An audit's findings depend on the **true** gaps it samples, scaled by the audit's thoroughness, so a weak company that audits lightly looks better than it is. That's a deliberate test of ONE.

**Actions** from events and audits get due dates by severity. Each month an open action closes with:

> P(close) = base_close × (1 − load_penalty × owner_load) × (culture ÷ 100)

**Documents.** Reviews fall due from `DOC-REG-001`. A review is done on time with a chance that falls with the owner's workload.

**Writes:** `AUDIT-PLAN`, `AUDIT-FIND`, `AUDIT-ACT`, `ACT-OPEN`, `ACT-OVERDUE`, `DOCS-OVERDUE`, `PROC-CURRENT`, `PROC-FB`, `DRILLS`, `LEAD-VISITS`, events of type *Audit finding*, document review dates.

### 7.10 Finance

Each cost is held **in the currency it is incurred in**:

| Currency | Costs |
|---|---|
| TT$ | Staff (salaries, allowances, on-costs), local contractors and services, local materials, fixed costs (offices, leases, insurance placed locally, IT) |
| US$ | Helicopters, vessels, international specialist contractors (for example NDT crews), imported materials and spares, crude and gas revenue |

US$ amounts are converted to TT$ at that month's rate from the market schedule. Operating cost is reported in TT$; lifting cost in US$ per boe (TT$ amounts converted back at the same month's rate). A weaker TT dollar therefore raises the TT$ cost of the US$ items. That's how an economic shock reaches the operating cost line.

**Revenue**

> oil revenue = oil sold (bbl) × (oil price − quality and freight discount)
> gas revenue = gas delivered (MMscf) × heat value (MMBtu per MMscf) × gas price

**Operating cost**, by category:

| Category | Rule |
|---|---|
| Staff (TT$) | people in post × loaded monthly cost by grade (rates in `BPM-VAL-001`, converted at the planning rate) + overtime at premium |
| Contractors | contractor hours × contractor rates |
| Logistics | helicopter flight hours × hourly rate + boat days × day rates (shared trips from 7.5) |
| Maintenance and materials | PM and CM hours × rates + materials per work order |
| Chemicals and consumables | per barrel and per MMscf processed |
| Incidents | repair cost + clean-up cost + investigation cost per event |
| Fixed costs | insurance, leases, IT, office: a monthly amount |

> lifting cost (US$/boe) = operating cost ÷ (oil bbl + gas MMscf × 1,000 ÷ 6,000)

**Lost value** = deferred barrels × netback. It is not booked as a cost but is tracked, because ONE's value views use it.

**Capex** comes from the plan and the scenario (new wells, repairs over a threshold, projects).

**Writes:** `OPEX`, `LIFT-COST`, and `FIN-REG-001.csv` (one row per month and cost category, with its currency, the amount in that currency and the TT$ million equivalent; plus crude and gas revenue and the operating budget).

### 7.11 Continuous improvement

CI items are raised from four sources: KPI breaches, audit findings, events and staff ideas, each at a rate. They move through the CI stages in `CI-REG-001_history.csv`. When an item is **verified**, its benefit is applied as a parameter change from that month on, for example "inspection bundling cuts offshore trips 40%". Benefits can have side effects that are also parameter changes, as the real CI-2024-001 had on deferrals.

**Writes:** `CI-REG-001.csv`, `CI-REG-001_history.csv`, `BPM-SCN-001.csv` (dated process changes), and model revisions where a CI item changes a process.

### 7.12 Newsworthy moments

The simulator writes **moments**, not stories. A moment is a dated record with: type, site, element, people involved, linked KPIs, events or CI, importance (1 to 3) and tone (good news, bad news or neutral). Moments are raised by rules:

| Moment | Rule |
|---|---|
| Milestone | A KPI beats its target for 3 months running; a campaign completes; a long-open item closes |
| Incident | Any LTI, Tier 1 or Tier 2 event, or spill over a threshold |
| People | A senior hire, a long vacancy filled, a retirement, training milestones |
| Improvement | A CI item verified with a measured benefit |
| Operations | A turnaround, a new well online, a weather shut-in, a record month |
| Community | A grievance resolved or a visit (from a base rate) |

A separate **news writer** (a later stage) turns each moment into a Markdown story from the ONE news template, and highlights into highlight files. The writer may only use facts from the moment, so the stories never contradict the data.

**Writes:** `timeline/moments.csv` and `timeline/briefs/<moment_id>.md` in the pack, in the format of ONE Data Standard Part G (v0.4). Moments come from four sources: storyline plants, visible scenario changes (a change carries a `moment` block when the company would announce it), serious recorded events (lost time injury, Tier 1 or 2, a spill of a barrel or more) and headline measures crossing their target and staying there three months. Stories and highlights are written later by the news writer into `news/` and `highlights/`, each naming its moment.

## 8 The reporting layer

ONE sees only what the company records. Between the true state and the pack sits a reporting layer:

| Effect | Rule | Why it matters |
|---|---|---|
| **Under-reporting** | Near misses and first aid cases are recorded with probability `report_share × culture ÷ 100` | A company with a weak culture shows *fewer* near misses: a classic trap that ONE must not misread as good news |
| **Late entry** | Some records arrive a month late (`late_share`) | Recent months look better than they will |
| **Corrections** | A share of values is corrected later with a note | Tests the Data Standard's correction rule |
| **Measurement error** | Inspections and meters report true values with error | Allocation imbalance, inspection findings |
| **Missing data** | An occasional KPI month or file is missing (scenario-controlled) | Tests the build report and data-champion checks |

The answer key (section 10) always holds the **true** figures beside the recorded ones.

## 9 Scenarios

A scenario is a JSON file with a name, a description, a seed, a period and a list of dated changes:

```json
{
  "name": "Drifting into failure",
  "description": "A cost-cutting year at a mature operator: maintenance deferred, an integrity lead not replaced, reporting falls off, ending in a Tier 1 release.",
  "seed": 2027,
  "period": { "from": "2027-01", "to": "2027-12" },
  "changes": [
    { "from": "2027-02", "set": "oil_price", "path": [80, 72, 66], "note": "Price falls over three months" },
    { "from": "2027-04", "set": "opex_budget_factor", "value": 0.8, "note": "Operating budget cut 20%" },
    { "from": "2027-05", "event": "role_vacant", "role": "Inspection Lead", "months": 6 },
    { "from": "2027-06", "set": "culture", "site": "PAP", "ramp_to": 55, "over_months": 6 }
  ]
}
```

**Change kinds**

| Kind | Example |
|---|---|
| `set` a parameter from a month (optionally with a ramp or a path) | price path, budget factor, wear rate, base rate of an event type |
| `event` a one-off happening | `role_vacant`, `leaver`, `hurricane_shutin`, `turnaround`, `new_well`, `contractor_change`, `regulator_audit`, `campaign`, `major_release` |
| `plant` an outcome that must happen (rarely) | force a specific event on a date, for a storyline; marked as planted in the answer key |

**Library of starter scenarios** (stage 2): steady operator; drifting into failure; recovery after an incident; cost-cutting year; growth (new field and more contractors); hurricane season.

Scenarios prefer to change **causes** (prices, budgets, people, wear) and let outcomes follow. `plant` is used only to guarantee a storyline beat, and is always disclosed in the answer key.

## 10 The answer key

Every simulated pack has `truth/` beside its data (left out of the site, kept for checks and demos):

| File | Holds |
|---|---|
| `truth/run.json` | Parameters file name and checksum, scenario, seed, engine version, period, run date |
| `truth/plants.csv` | Each scenario change and planted event: date, kind, what it should cause, which ONE view should show it, by when |
| `truth/true_kpis/` | KPI histories as they truly were, before the reporting layer |
| `truth/state.csv` | Monthly true condition variables (section 6) by site |

The **detection check** (a later stage) reads `plants.csv` and the built portal data. For each plant it reports: **caught** (and how many months after the cause), **caught late**, or **missed**. It also reports **false alarms**: things ONE flagged that nothing planted or caused.

## 11 Outputs

A run writes a complete pack in the existing shapes:

| Pack file | Written by |
|---|---|
| `pack.json` | Run (name, period, scenario, seed, engine version, `made_by: "simulated"`) |
| `kpi/kpis.csv`, `kpi/targets.csv` | Copied from the baseline pack (definitions and targets are company decisions, not outcomes) |
| `kpi/history/<KPI>.csv` | Calculated from the modules (sections 7.1 to 7.11) |
| `registers/` fixed lists (assets, SCEs, risks, controls, process register, value assumptions) | Copied, with current status columns updated |
| `registers/` histories (events, actions, MOC, health, risk history, ledgers, capacity, CI, scenario log, document register dates) | Generated |
| `highlights/`, `news/` | News writer, from moments |
| `truth/` | Answer key |

**Charts and playback** need no extra files. Every record is dated, so the viewer shows the company as it was in any month by filtering on date. A monthly snapshot is added only for anything that cannot be rebuilt from dates.

## 12 Calibration

**Stage 1 acceptance test.** With the empty scenario, the baseline parameters and a 34-month run (January 2024 to October 2026), the simulated pack must sit in the same ranges as `ace-default`:

| Measure | `ace-default` level (2024–2026) | Accept if the simulated monthly values fall mostly within |
|---|---|---|
| Crude production, company | about 6,300 bbl/d (PAP about 2,600, CHB 500, SAP 270, LND 2,900) | ±10% of level, same site split |
| Sales gas | about 38–42 MMscf/d | ±10% |
| Production efficiency | mostly 93–97%, dips to about 80% in bad months | same shape: high with occasional dips |
| Operating cost | about TT$ 64–75 million a month | ±10% |
| Lifting cost | about US$ 23–30 per boe | ±15% |
| Employee / contractor hours | about 52,000 / 64,000 a month | ±5% |
| Near misses reported | about 15 a month | ±30% |
| First aid cases | about 2 a month | ±50% |
| Recordable cases (MTC + RWC + LTI) | about 14 over 34 months | 8–22 |
| PSE Tier 3 / Tier 2 | about 2.6 a month / 5 in 34 months | ±50% / 2–9 |
| SCE work done on time | about 87–95% | same range |
| PM compliance | about 82–89% | same range |
| Corrective backlog | about 3.5–5.5 weeks | same range |
| MOCs raised | about 10 a month | ±30% |
| Critical roles vacant | 2–4 | same range |

Public ranges (industry reporting on injury rates, lifting costs and production efficiency) are used only to check that the baseline is plausible. They are named in the parameter register's `source` column, and never shown on the site.

**Process check (v0.3).** Each process is also judged against its own model: cases a year within ±30% of `volume_per_year`, no lane above 100% of its hours, and at least 60% of cases closed by their due date. MOC and Inspection are judged against the reference pack instead. `sim/check.py` prints this as a second table.

**Sensitivity check.** Each starter scenario must move the outcomes it is meant to move, in the right direction, and by a believable amount. For example, the cost-cutting year should show PM compliance falling within 2–4 months, and events rising 3–9 months later.

## 13 Parameter register

All numbers live in `sim/params/<name>.csv`. Nothing in the code is a hidden number.

| Column | Meaning |
|---|---|
| `key` | Permanent name used in this document and the code |
| `module` | 7.1 to 7.12 |
| `site` / `class` | Where it applies (blank = everywhere) |
| `value` | The number |
| `unit` | Unit |
| `basis` | Why this value (calibrated to `ace-default`, public range, assumption) |
| `source` | Where the value or range comes from |

**Starting set** (values are first estimates, to be tuned in stage 1):

| Key | Module | Starting value | Unit | Basis |
|---|---|---|---|---|
| `oil_price`, `gas_price`, `fx_ttd` | 7.1 | 95 · 5.30 · 6.78 | USD/bbl · USD/MMBtu · TTD/USD | `BPM-VAL-001` |
| `price_volatility` | 7.1 | 0.06 | per month (oil) | Assumption |
| `plan_opex_per_boe` | 7.1 | 26 | USD/boe | Calibrated to `ace-default` lifting cost |
| `k_price`, `k_overrun` | 7.1 | 100 · 150 | points | Assumption: a 20% price fall or 13% overrun gives pressure of about 20 |
| `base_attrition` | 7.2 | 0.07 | per year | Assumption |
| `hire_months` (L3–L4 / L5–L7) | 7.2 | 5 / 3 | months | Assumption |
| `ot_cap` | 7.2 | 0.15 | share of hours | Assumption |
| `new_starter_competence` | 7.2 | 60 | 0–100 | Assumption |
| `pm_restore`, `repair_level` | 7.4 | 15 · 90 | condition points | Assumption |
| `wear_rate` by class | 7.4 | 0.6–2.0 | points per month | Assumption, tuned to SCE failure counts |
| `base_fail`, `f_slope` | 7.4 | by class · 3.0 | per month · – | Tuned to about 1.2 SCE test failures a month |
| `d_pressure` | 7.3 | 1.5 | – | Assumption |
| `base_rework` | 7.5 | from the process model | per pass | Process models |
| `r_comp`, `r_load` | 7.5 | 1.0 · 0.8 | – | Assumption |
| `base_rate` (near miss, by site) | 7.6 | 15 a month company-wide, split by exposure | events | Calibrated to `ace-default` |
| severity shares (NM : FA : MTC : RWC : LTI) | 7.6 | about 100 : 15 : 1 : 1 : 0.8 | – | Calibrated to `ace-default` event mix |
| `m_ctrl` | 7.6 | 2.0 | – | Assumption: controls at half health double the rate |
| `decay`, `restore` (control health) | 7.7 | 1.5 · 20 | points per month · per pass | Assumption |
| `decline` by site | 7.8 | 8–15% | per year | Assumption, mature fields |
| `shutdown_days_loc` | 7.8 | 14 | days | `BPM-VAL-001` (`INSP_SHUTDOWN_D`) |
| `heat_value` | 7.10 | 1,030 | MMBtu per MMscf | Typical sales gas |
| `report_share` | 8 | 0.9 | – | Assumption: a strong culture records 90% of near misses |
| `late_share` | 8 | 0.03 | – | Assumption |

## 14 Implementation (for the build stages)

- **Where:** `sim/` (engine, `params/`, `scenarios/`, `VERSION`, `README.md`), writing to `packs/<name>/`.
- **How it is run:** a GitHub Actions button ("Run simulation", Actions tab) with a choice of scenario and pack name. The pack lands on a new branch with a pull request for review and merge. No terminal and no installation on Wilmark's machine.
- **Language:** Python 3, standard library only: nothing to install, and the same results on any machine. The existing ACE generators are Python too.
- **Speed target:** a 12-month run in under a minute.
- **Checks on every run:** the pack passes the portal build report with no problems; the acceptance ranges (section 12) are printed as a pass or fail table for the baseline.

**Build stages**

| Stage | Delivers |
|---|---|
| 1 | Engine with modules 7.1 to 7.10; reporting layer (under-reporting; late entry and corrections follow in stage 2); market schedule; baseline scenario with the ACE storylines; `ace-sim-baseline` pack checked against section 12. The CI register is copied from `ace-default` until stage 5, and the CI effects in the baseline come from scenario changes that mirror the real ACE CI items |
| 2 | Scenario file support; starter scenarios; pack switcher on the site |
| 3 | Process findings layer in the portal (works on any pack, simulated or real) |
| 4 | Chart catalogue and playback viewer with moment markers |
| 5 | Answer key check, CI module (7.11), news writer |

## 15 Review decisions (1 December 2026)

| # | Question | Decision |
|---|---|---|
| 1 | Period | Replay 2024–2026 as alternative histories of ACE's own years. No future years for now. |
| 2 | People list | Fixed. Restructuring or hiring needs show in the data (staffing gap, contractor hours, overtime, uncovered critical roles), not in the staff list. |
| 3 | Money | TT$ for locally incurred costs, US$ for US$-priced items and revenue, converted with a monthly exchange-rate schedule (about 6.8 today, able to move in a depressed market). |
| 4 | Storylines | Kept. The baseline scenario carries the ACE storylines (PL-101 corrosion, CPF alarm flood, Gas Buyer meter error, SOU-15 annulus pressure, K-2301 seal release, the 2024 storm shut-in, boat-transfer near miss) as scenario changes and disclosed plants. |
| 5 | Finance depth | Operating cost by category is enough for now. |
