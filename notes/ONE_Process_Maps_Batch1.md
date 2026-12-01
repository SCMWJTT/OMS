# Process maps, batch 1 (for the simulator session)

Six processes mapped to ONE-PRS/2 following `ONE_Process_Mapping_Brief_for_Simulation.md`.

| Process | Steps | Lanes | Volume / yr | Ledger sample | Arrivals |
|---|---|---|---|---|---|
| ACE-COW-PRS-001 Permit to Work | 18 | 5 (1 contractor) | 5,600 | 0.1 | maintenance hours from MNT-PRS-001:S11 |
| ACE-MNT-PRS-001 Maintenance Planning and Scheduling | 17 | 8 | 3,000 | 0.2 | asset plan plus defects |
| ACE-MNT-PRS-002 SCE Deviation | 12 | 7 | 60 | 1 | outcome of MNT-PRS-001:S10 "Needs deferral" |
| ACE-AIM-PRS-002 Anomaly Management | 16 | 7 (1 contractor) | 45 | 1 | outcome of AIM-PRS-001:S11 "Anomaly found" |
| ACE-OPS-PRS-001 Operating Limit Management | 14 | 6 | 80 | 1 | events (excursions) plus limit proposals |
| ACE-LOG-PRS-001 Offshore Trip Planning and Manifesting | 14 | 7 (1 contractor) | 2,400 | 0.25 | rate plus trips from AIM, MNT, COW |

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
