# Process maps, all 20 (for the simulator session)

All 20 processes in BPM-REG-001 are now mapped to ONE-PRS/2 following `ONE_Process_Mapping_Brief_for_Simulation.md`. MOC and Inspection have ledgers; the other 18 show as Designed until the simulator writes theirs.

## Batch 1

| Process | Steps | Lanes | Volume / yr | Ledger sample | Arrivals |
|---|---|---|---|---|---|
| ACE-COW-PRS-001 Permit to Work | 18 | 5 (1 contractor) | 5,600 | 0.1 | maintenance hours from MNT-PRS-001:S11 |
| ACE-MNT-PRS-001 Maintenance Planning and Scheduling | 17 | 8 | 3,000 | 0.2 | asset plan plus defects |
| ACE-MNT-PRS-002 SCE Deviation | 12 | 7 | 60 | 1 | outcome of MNT-PRS-001:S10 "Needs deferral" |
| ACE-AIM-PRS-002 Anomaly Management | 16 | 7 (1 contractor) | 45 | 1 | outcome of AIM-PRS-001:S11 "Anomaly found" |
| ACE-OPS-PRS-001 Operating Limit Management | 14 | 6 | 80 | 1 | events (excursions) plus limit proposals |
| ACE-LOG-PRS-001 Offshore Trip Planning and Manifesting | 14 | 7 (1 contractor) | 2,400 | 0.25 | rate plus trips from AIM, MNT, COW |


## Batches 2 and 3

| Process | Steps | Lanes | Volume / yr | Arrivals |
|---|---|---|---|---|
| ACE-INC-PRS-001 Incident Reporting and Investigation | 16 | 6 | 270 | events (INC-REG-001_events), plus OPS-PRS-001:S06 and AIM-PRS-002:S04 |
| ACE-RSK-PRS-001 Risk and Control Review | 13 | 6 | 60 | review dates in RSK-REG-001, plus failed controls from INC-PRS-001:S10 |
| ACE-EMR-PRS-001 Emergency Drill and Exercise | 12 | 5 | 100 | exercise programme |
| ACE-ENG-PRS-410 SIS Safety Lifecycle | 13 | 7 (1 vendor) | 14 | outcome of MOC-PRS-001 instrumented changes |
| ACE-WEL-PRS-001 Well Handover | 10 | 6 | 30 | completions and interventions |
| ACE-WEL-PRS-002 Annulus Pressure Management | 11 | 5 (1 contractor) | 40 | abnormal readings, plus WEL-PRS-001:S08 |
| ACE-DOC-PRS-001 Controlled Document Publication | 12 | 6 | 120 | review dates, plus MOC, INC lessons, audit findings |
| ACE-PRF-PRS-001 Audit Planning and Follow-up | 13 | 6 | 24 | annual audit plan |
| ACE-CON-PRS-001 Contractor Pre-qualification | 11 | 7 (contractor) | 80 | new scopes and renewals |
| ACE-HMA-PRS-001 Allocation and Custody Transfer | 12 | 7 (buyer and partners) | 36 | one close a month for oil, sales gas and crude export |
| ACE-BPM-PRS-001 Process Register Maintenance | 10 | 6 | 30 | owner requests and organisational MOC |
| ACE-BPM-PRS-002 Process Review and Improvement | 10 | 6 | 30 | annual review per process, plus triggers |

There are twelve more delay-cost keys in BPM-VAL-001 and 73 more BPM-CAP-001 rows, in both packs.

Controls: 37 controls were added to RSK-REG-002 (and their first entries to RSK-REG-002_health) in both packs, so that every process has a control score:
- C-INC-001 to 008
- C-EMR-002 to 006
- C-ENG-001 to 007 (SIS)
- C-DOC-001 to 006
- C-PRF-001 to 005
- C-CON-001 to 006

Each control is tied to a section of its document and to a model step. Their health is a mix of Effective, Not tested and Degraded. The C-EMR-001 and C-HMA controls already in the register are now linked to their processes. The BPM-REG-001 controls column is filled for every mapped process. A test run of the baseline scenario picked up all the new controls.

Gap still open: ACE-HMA-PRA-001 has not been written yet, so its three controls stay planned and untested.

## What is new in the model files (schema updated)

- `drivers`: arrivals, branches (`rises_with` / `falls_with` state drivers), waits (reason code), outcomes (hand-offs to other processes) and feeds (KPIs and registers).
- `learning`: where the difference shows under each scenario (`steady`, `drifting`, `recovery`, `cost_cutting`, `growth`). This is the starting answer key for `truth/plants.csv`.
- `due_days`: when a case has no due date of its own, it should close within this many days.
- `sim_defaults.ledger_sample`: for high-volume processes, the share of cases to write to the ledger. The KPI keeps the full count. Change it if the simulator handles volume differently.
- `branches[].reason`: the rework reason for each rework loop.
- Value model `delay-cost`: cost of waiting = days waiting × `VAL[delay_key]`. There are six new keys in `BPM-VAL-001`, in both packs.
- Two new KPI measures:
  - `closed_by_due`: share of closed cases that closed by their due date, or by opening + `due_days` when there is no due date.
  - `branch_rate`: share of passes at `step` that took `branch`.

## Registers changed (both packs)

- `BPM-CAP-001`: 40 rows. Each lane is sized to its modelled load at about 72% utilisation. The TA, Area Authority and planner lanes are set tighter so that bottlenecks can appear.
- `BPM-REG-001`: the six processes are now set to Current, Rev 01, maturity 2.

## Portal

A model with no ledger in the active pack now shows as **Designed**:
- design tiles in place of measures
- planned branch shares, waits and step times
- KPI targets with no values yet

Once the simulator writes `BPM-LOG-<id>_*.csv`, the same page shows measured data with no change to the code.

## Not done here

- The owner of SCE Deviation in the register, Marc Gomes, has left. The owner has been kept as it stands in the register.
- ACE-LOG-PRA-001 has not been written yet, so the Logistics model points at the commitments in the Contractor and Logistics Policy.
