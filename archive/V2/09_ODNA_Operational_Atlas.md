# ODNA V2 — operational atlas and evidence overlays

**Date:** 17 December 2026

## Product direction

Documentation-derived ODNA is the flagship, commercially useful without operational data ingestion. It describes the intended operation; optional evidence overlays describe reported, planned or simulated values. Do not conflate documented or simulated relationships with real execution. An observation does not create topology.

## How to evaluate the new atlas

1. Open **ODNA Operations Map** / `#/odna-map`. The default documented inspection interface map shows four connected processes over two levels. Follow the explicit anomaly handover into anomaly management, repair orders into maintenance planning and safety-critical deferrals into the SCE deviation process. Select an arrow to see the source step and payload; select a process to examine its connections.
2. Select **Activity map** for the inspection process. Source-defined stages and activities appear, with exact workflow and typed transfer links. Choose **People and resources** to isolate declared personnel/equipment transfers. Click **Animate transfers** to see direction. Animation is illustrative, not real travel or rate.
3. Select S06 (Book transport and manifest crew), then **Explore connections**: a logistics role, work sequence, artefacts, application, engineering/policy sections and transfer endpoints appear grouped by ODNA type. Click a connected element in the inspector to refocus; Back returns. Search for C-AIM-004 or pipeline corrosion, switch to Safety and governance and include reference-register links where relevant. No inferred links.
4. Turn on **Demo observations**. The map topology stays unchanged. Choose Recorded visits, Median activity time/waiting, or the illustrative cost, personnel, equipment or control-check measurements. Inspect the period, kind and source. The example campaign/transfer/cost/assurance quantities are explicitly simulated assumptions; ledger-derived statistics use existing selected-pack records.
5. Use Import observations or download templates to save a scoped CSV, XLSX or JSON sample. Edit a documented metric/value in a valid row and import. Unknown IDs or mismatched revisioned transfers are rejected. Imported observations are local and temporary, not committed to any source register.
6. Choose another process or all mapped processes; the same diagram engine uses existing explicit relationships. The original source explorer and problem investigation remain under their links.

## Implementation

- `portal/src/odna-map.js`: pure source projections, type lenses and strict observation validation with exact scoped IDs. No heuristic ontology connections.
- `portal/src/odna-map-ui.js`, CSS: actual navigable diagram with distinct visual semantics, arrow inspection, source links, type families, scope/zoom, optional animated transfer direction and evidence mode.
- Illustration Standard v1.2 and theme define atlas views, colours and semantics; new [ONE-ODNA-OBS/1](../../standards/data/ONE_ODNA_Observation_Standard.md) file standard. Existing process maps and document protocols remain authoritative.
- ACE baseline: 78 declared transfers, 23 cross-process interfaces. 684 valid demo observations across 20 processes, including seven expressly assumed demonstration rows. No new source process/asset relationships.
- Build and automated graph, scope, overlay validation, mock-render/click/CSV tests and XLSX template generation tests. A local real browser attempt was blocked because the installed Chromium launcher has no browser binary; visual QA and XLSX browser round-trip remain to verify in the deployed site.

## Boundaries / next phase

The reference register option adds declared reference links, not actual status overlays. The numeric overlay is not a live feed or a general ETL tool; there is no persistent import, event replay, automatic root cause, quantified causal/value allocation or P&ID reconstruction. Future work should add supported measured time-series/condition/events, persistent pack loading and more facility-specific connectivity as sources become available. Make animation meaningful and keep documented topology useful without evidence.
