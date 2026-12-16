# ODNA — operational structures, process mapping and visualizations

**Date:** 16 December 2026
**Status:** Proposed extension of the implemented semantic operating model and existing process framework.

## 1. Core decision: ODNA complements process mapping

Keep the existing 20 mapped ACE processes and ONE-PRS/2 schema, their controlled document links, stages, swimlanes, branches, cycles, artefacts, targets, source mappings and execution ledgers. ODNA should supply their reusable operational context and make that context navigable. Do not replace a controlled process definition with a guessed workflow.

A process map remains the authoritative expression of sequence, decisions and loops. ODNA connects its steps to the documents, people, assets, risks, controls and flows that explain them. A document-derived sequence is a local fragment, not automatically an approved end-to-end process.

```mermaid
flowchart LR
  A[Approved documents] --> D[ODNA operational elements]
  B[Existing process models] --> D
  C[Company registers and execution data] --> D
  D --> E[Process and work view]
  D --> F[Information and resource flows]
  D --> G[Risk and control view]
  D --> H[Efficiency and improvement views]
```

The architecture uses existing source IDs. ODNA does not own a second copy of the process model or its facts.

## 2. Minimal operational vocabulary

The unit of work is the central organising element. Use the existing object types and add only those necessary for operational questions.

| Family | Core elements | Required meaning |
|---|---|---|
| Work | Process, stage, activity, decision, handover | Purpose, owner/participants, explicit sequence, expected result |
| Resources | Role/person, asset/site, equipment, material, utility, contractor, capacity | What is needed, location, quantity/unit or availability when known |
| Information | Procedure, requirement, record/artefact, application, knowledge/competence | What is created, read, updated, approved or transferred |
| Risk and governance | Hazard, threat, risk, control/barrier, constraint, permit, standard | What is protected, accountable role, requirement and evidence |
| Value and performance | Objective, KPI, production, cost, downtime, loss, opportunity | Unit, measurement period, target, source and allocation basis |
| Feedback | Event, finding, action, change, improvement, lesson | What occurred, what was changed, impact and verification |

Every element should retain a stable type-scoped ID (or revision-scoped source locator until a durable ID exists), source, revision/time or applicable period, and status. Keep prescribed, observed/reported, assessed and suggested information distinguishable. “Unknown” is not “not applicable”, and a missing relationship is not automatically noncompliance.

### Activity anatomy

```mermaid
flowchart LR
  I[Inputs] --> A[Operational activity]
  A --> O[Outputs / outcome]
  R[People, equipment, time, systems] --> A
  C[Requirements, controls, operating limits] -. govern .-> A
  A --> E[Execution records and evidence]
```

Where available, describe the activity's owner/participants, trigger, decisions, inputs/outputs, resources, governing requirements, risk controls, evidence, performance targets, and measured time, cost or quantity. Avoid creating obligatory empty fields. A field is necessary only when material to the activity. Do not substitute a numeric value when no evidence exists.

## 3. Distinguish sequencing, transfer and context

A single process step may be connected by several different relationships. They must not all mean “next”.

| Relation | Semantics | Example |
|---|---|---|
| Sequence / branch | Explicit workflow transition and decision condition | S03 decision leads to S04 or S05 |
| Assignment | Role performs/approves/owns work | A Technical Authority endorses a deferral |
| Artefact | Creates, reads, updates or transfers information | Deferral record created; RBI plan read |
| Resource | Requires, uses, occupies, transfers or consumes | NDT crew, tools, transport, spare parts, utilities |
| Requirement | Governs, implements or requires evidence for | Inspection deferral practice |
| Risk/control | Exposes, addresses, mitigates, records health, verifies | Control ID explicitly linked to a step |
| Performance | Measures activity, outcome, delay, cost, loss | Actual elapsed time from step events |
| Improvement | Targets, changes, evaluates | CI item targeting mobilisation or readiness |

Do not infer sequence or a validated causal relationship from proximity, similarity of labels, or a generic section citation. Keep exact identifiers, source records and declared edge direction. Treat a shared input/output name as a candidate connection until confirmed.

## 4. Flows: use what already exists

ONE-PRS/2 already defines `flows` with from, to, type and carries, `inputs`, `outputs`, `systems`, and artefact CRUD touches. These fields are richer than the first ODNA pilot's current relationship projection. Expose them in ODNA before proposing a new schema.

| Flow | What moves | Where to obtain evidence |
|---|---|---|
| Material/equipment | Feedstock, product, parts, tools, waste, utilities where appropriate | Plant/asset data, supply and transport records, declared model flows |
| People | Physical mobilisation and work allocation (do not confuse) | Crew/trip records, capacity and lane definitions |
| Information/knowledge | Work packs, drawings, reports, permits, approvals, operating knowledge and lessons | Existing artefact catalogue, CRUD, records and source IDs |
| Financial | Costs, revenue or monetary transactions when allocated and supported | Existing finance register, BPM value assumptions and actual cost data |
| Value/performance | Contribution to production, quality, reliability or risk reduction | Objective, KPI, measured outcomes and benefit basis |

Value is a performance overlay rather than a literal physical flow. Do not equate expected risk reduction, avoided cost or a simulated result with realised profit. Represent quantities, units, time and direction only when evidence exists. Use a typed transfer with from/to, carried item, optional quantity/unit/time/cost, and provenance; keep sequence separate.

## 5. Existing inspection process: first pilot

The controlled model [ACE-AIM-PRS-001](../../processes/ACE-AIM-PRS-001.json) has five stages: plan and decide; prepare and mobilise; inspect and report; assess; reset the cycle. Retain its authoritative branches and cyclic logic.

The actual model already provides:
- S02 → S05: inspection scope (information).
- S06 → S09: NDT crew by helicopter (people) and NDT equipment by supply boat from Point Lisas (material).
- S10 → S11: inspection report and thickness data (information).
- S12 → ACE-AIM-PRS-002: anomaly handover (cross-process information).
- S13 → S02: updated RBI plan/history for the next cycle (information).
- S04: endorse deferral with safeguards; deferral request input, deferral record with expiry output, control links C-AIM-004 and C-AIM-010, document refs and named threshold; artefact B03 created and B01 read.

The same work can be shown in several targeted views, all using this existing model rather than separately drawing or maintaining diagrams:

| View | Visual question | Existing data / proposed addition |
|---|---|---|
| Process/swimlane | Who does what, and when? | Existing stages, lanes, next/branches; preserve decision labels |
| Information | What record is transferred or changed at each step? | Existing flows, inputs/outputs, artefacts, CRUD; tie names to canonical IDs only where confirmed |
| Physical/logistics | Where do crew and tools move? | Existing people/material flows; use industrial and transport icons |
| Risk and integrity | Which controls govern this work and what sources establish them? | Existing control IDs, risk registers and cited sections; no invented threat linkage |
| Operational efficiency | Where does work wait and what is the impact on capacity/cost? | Existing cases/events, arrival/start/finish, reason codes, capacity, targets, actual cost basis |
| Improvement | Which wait, loss or control weakness is being addressed? | CI register and evidence; show verified benefit separately from estimated benefit |

### Worked flow

```mermaid
flowchart LR
  A[S06 Book transport and manifest crew]
  B[S09 Perform inspection]
  C[S10 Report findings]
  D[S11 Assess fitness for service]
  A -->|NDT crew by helicopter| B
  A -->|NDT equipment by supply boat| B
  C -->|Inspection report and thickness data| D
```

These are selected transfers explicitly listed in the existing process model, not the complete process route.

## 6. How process mapping should work

1. Pick a high-value process, e.g. inspection, maintenance planning or MOC.
2. ONE gathers linked approved documents, extracted numbered procedures, exact role/record/control IDs and existing process definition.
3. Show the candidate activities and source links; identify gaps/ambiguities without inventing sequence or roles.
4. Process owner validates end-to-end sequence, branches, handovers and responsibilities or extends the existing ONE-PRS model.
5. Add or confirm resource, information, risk and control links at the relevant stage/step. Reuse IDs and data already maintained.
6. Use the existing process maps, cases/step events, capacity and cost assumptions to compare modelled and recorded work.
7. Generate selected diagrams and overlays from the underlying ODNA. Revise the authoritative source when it changes, then regenerate.

This reduces repetitive modelling and documentation effort, while preserving process ownership and verification.

## 7. Other visualizations

| Level | Purpose and diagrams |
|---|---|
| Facility / site | Simple operations overview or high-level material/product path; asset, system and process interfaces. Do not infer P&IDs, physical connectivity or safe operating conditions from procedures. |
| Process | Stage/step view, swimlanes, artefact and resource-flow views, bottleneck diagram |
| Activity | Focused input–work–output diagram with actor, resource, controls, source and measurement details |
| Risk | Existing bow-ties, barrier health and link to relevant assets/activities; precise threat/consequence allocation must be maintained in the source |
| Responsibility | Role-to-process/activity views and requirement/approval allocation; no RACI assignments without explicit evidence |
| Improvement | Actual-versus-target overlay and CI impact map; cost or risk benefits only with recorded basis and verification |
| Document | Local procedure and role/activity visualization, governed wording, links back to the actual paragraphs |

Keep the map progressively navigable and provide a legend. Default to a small useful view. Do not display all relationships at once.
