# ONE V2 — ODNA investigation pilot and customer test guide

**Date:** 16 December 2026
**Status:** Implemented on the V2 review branch; production deployment follows normal GitHub approval/merge.
**Purpose:** Show how structured operational knowledge in ONE becomes usable to understand a real operational question, not merely an inventory of objects.

## The problem

An inspection improvement was raised because offshore inspections were not being completed on time. Does mobilisation wait primarily for transport capacity, scheduling, or something else? The inspection process and its time logs already exist. ODNA connects the work to its inputs, outputs, accountable roles, equipment/people transfers, risk context, objectives and previous improvement.

The selected ACE Steady Operator pack is simulated. Revision 02 of the inspection case ledger contains 204 cases; over its recorded arrival span 2025-06-01 through 2026-11-23, step S06 has 199 timed visits. Its median wait before work starts is 261.28 hours (10.9 days); median active duration is 1.13 hours. It has the highest measured median waiting among the process activities in this cohort. Batch is coded against 71,787.92 of 75,621.93 waiting visit-hours (94.9%). This does not prove a causal bottleneck or that such an improvement should be implemented without validating records and risks.

## Test steps for an operations manager

1. Open ONE and select **ODNA Operations Map**. Click **Start investigation**. The inspection example opens by default; the current case revision is selected if present.
2. Read the problem and waiting/active time cards. Look at the median waiting map: S06, **Book transport and manifest crew**, should be the top bar in the ACE Steady Operator revision 02 cohort. Click a different bar and note the entire investigation changes.
3. Look at the activity map. Identify the work order input, logistics role, flight/boat booking and manifest outputs, referenced engineering / policy material, and the data records and application. The work step and its physical transfers remain distinct. See NDT people travel by helicopter and equipment by supply boat, and return crew from S10; the map is the prescribed pathway, not a record of actual flights.
4. Inspect the risk and objective context. The related process objectives include integrity and lifting cost; process-level risk links are explicitly labelled and not assigned to S06. An absence of a listed control link on the step is not proof of noncompliance. Do not trade safe practice for speed.
5. Inspect recorded reasons and site medians. Compare SAP/PAP/CHB with shore sites and filter the scope by one site, case opening year or revision. Open the longest timed cases to check case IDs, asset, arrival/start timestamps and stated reason. The shares describe recorded waiting hours; validate the cause with personnel and operational evidence.
6. Read the CI record CI-2024-001 (bundling inspections into campaigns). The register states baseline 61, target ≥90, recorded actual 88 for original-due-date offshore inspection %. Read the note on deferral trade-offs and linked MOC. That is a historical reported improvement and not a recalculation from the current cohort.
7. Discuss a next investigation: are campaign frequencies and readiness rules appropriate without increasing deferrals/risk? Agree a target and verify the result in actual evidence; use the existing CI and MOC processes for approval. Re-run the same investigation with comparable sites, periods, revision, and control/outcome metrics.
8. Select another process (e.g. Maintenance Work Management or MOC) in the same form. The system selects the measured activity with the longest median wait, or a defined activity when no records are available; pick an activity manually as needed. The same types, visual grammar and investigation steps apply without new diagrams.

## Selection logic — why these ODNA features?

| Family | Selected feature | Operational reason |
|---|---|---|
| Work and decisions | Process/step, inputs, outputs, role, explicit branches | Locate the activity where the observed record waits. Understand what must be completed. |
| People, assets and resources | Site/asset from joined cases, role/lane, exact people/material transfers | Check where and how work moves; preserve differences between role assignment and physical movement. |
| Information and systems | Document sections, artefact CRUD, application, transfer payload | Find which instruction, work pack, booking, report or record enables the work. |
| Risk and governance | Explicit listed controls and their risk links; separate process risks | Identify safeguards and risks before changing how the work is done. |
| Performance and value | Valid arrival→start and start→finish timestamps, reason and site, objectives | Quantify the observed signal with units, cohort and coverage; determine the outcome worth protecting. No invented profit. |
| Events and improvement | Exact step-targeted CI, its recorded KPIs/status/notes and linked MOC | Understand what has been tried, identify trade-offs and close the improvement loop. |

The catalogue is implemented at `standards/operating-model/odna-types.json`. It groups all 30 existing graph types, plus definitions of projected features (stage, I/O, transfer, execution, measure, learning). These are query/projection structures rather than new master records; individual types have features relevant to the element and source. The Operations Map selector uses these groups.

## Technical and verification scope

- Existing ONE-PRS/2, ONE-OM/1 and document gateway unchanged. Read current design and scoped case visits directly from selected data pack; no added dataset or hand-authored mappings.
- New reusable analysis, context and UI modules in `portal/src/odna-investigation*.js`, stylesheet; build embeds the type catalogue. ODNA Operations Map links into the study and groups element types by family. Existing activity and transfer rendering reused (ONE-ODNA-ILL/1).
- Tests cover taxonomy completeness and registered icons, strict timestamp order, missing data, ambiguous/unmatched cases, repeated visits, scoped cohorts, explicit step-targeted improvements and exact source transfers, all existing ACE processes. Snapshot test for inspection S06.
- Planned: more investigation questions beyond waiting, matched before/after comparison, historical model reconstruction, structured event/measurement types, physical facility diagrams with authoritative connectivity, allocated cost/utility/value overlays, and full browser visual QA. No true root-cause claim, plant condition assertion, new control approval or guaranteed savings.
