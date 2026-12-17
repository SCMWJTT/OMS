# ONE V2 — change log and decisions

## 16 December 2026 — pre-V2 baseline

V1 reference: [9197d7b](https://github.com/SCMWJTT/OMS/commit/9197d7b96792b04fec6a1555f0cb073d8ba46076), following PR #26 (Simulator write-up parked). The document gateway, existing 20 process models, data packs, process-data requirement, simulation capability, icon registry, illustration theme/kit and portal already exist.

## 16 December 2026 — implemented ODNA foundation

[PR #27](https://github.com/SCMWJTT/OMS/pull/27) merged as [89e5e74](https://github.com/SCMWJTT/OMS/commit/89e5e749a1563e7cfd1ffb2460160d20d38cf79c).

- Semantic extraction module: `portal/src/operating-model.js`, `ONE-OM/1` focus export.
- New portal UI/CSS and navigation: `portal/src/operating-model-ui.js`, `portal/src/operating-model.css`, `portal/src/app.js`, process/risk detail links.
- Document-reader sequences (explicit numbered, local) and supported activity/role tables; styled statement extraction and source links.
- Process stage navigation and typed relationship explorer; risk pathway projection with conservative exact preventive control-to-threat allocation.
- Optional document-standard guidance, pilot Operating Model Standard, build and generic/snapshot tests.
- Build plus semantic tests and mocked UI checks passed; the live deployment workflow succeeded ([run #28](https://github.com/SCMWJTT/OMS/actions/runs/49729373260)). Live explorer and MOC document-derived view inspected. Full cross-browser and visual quality testing remains necessary.
- ACE Steady Operator: 5,693 objects, 12,073 relationships, 43 documents, 20 existing process definitions, 260 steps, 39 local sequences and 17 activity/role tables. These are descriptive development metrics; not customer value claims.

No approved Word revisions were modified. No new mandatory document gateway was added.

## 16 December 2026 — product decisions and next programme

- Name agreed: **ODNA (Operations DNA)**. Internal technical implementation remains Operating Model until the UI/standards rename is implemented.
- Audience: resource and energy operational managers, engineering, maintenance/integrity, process safety, reliability and efficiency. Avoid generic enterprise ontology or ERP expansion.
- Customer-facing emphasis: Operations, Work, Risk & Integrity, Efficiency, Improvement; less emphasis on object counts or an unbounded relationship graph.
- Use existing icon registry and illustration theme. Extend them for interactive maps and use explicitly typed flows.
- Preserve existing process maps and source data. Pilot deeper semantic links with Inspection Planning and Execution, then MOC and a downstream example.
- Archive all further V2 improvement notes in `archive/V2/`. Current standards remain authoritative in their original paths.

**Status:** The archive records these decisions and proposals. It does not itself implement a rename of the live page, new visualization framework, modified schema, or changes to the controlled documents.

## 16 December 2026 — ODNA product language proposal

ODNA is the proposed missing connection between prescribed operational knowledge and real operational execution. Record the generic DNA analogy and a proposed controlled vocabulary of operational elements, connections, instructions, pathways, evidence, outcomes and reusable patterns in [06](06_ODNA_Language_and_DNA_Analogy.md). Define sourced operational statements with typed verbs and context; do not force customers to learn graph notation. This is a proposal, with no change to active standards or the published site.


## 16 December 2026 — ODNA illustration framework implementation

Implemented the common ODNA visual grammar in the existing Illustration Standard v1.1 and theme, aligned registry use, extended the semantic model to include all declared process transfers (78 in the current ACE definitions), and integrated reusable activity context and transfer maps. The portal route is labelled ODNA Operations Map in this review branch. See [07](07_ODNA_Illustration_Framework_Implementation.md) for changes, build/test results and remaining limitations. No process definitions, controlled Word documents, or publication requirements changed. Full visual browser verification and deployment are pending.


## 16 December 2026 — ODNA problem-led investigation pilot

Added machine-readable `ONE-ODNA-TYPES/1` (six families, all current graph types and their relevant features) and a generic investigation in the ODNA Operations Map. It joins the existing process case/event evidence, ranks median waiting, distinguishes reported reason from causal proof, reuses activity/transfer maps, separates step control links from process-level risks, and exposes explicitly targeted CI and MOC. Default example: inspection mobilisation. Any mapped process, step, site, case opening year and revision can be selected. See [08](08_ODNA_Investigation_Pilot.md). No controlled documents, source ledgers, mandatory schema or publication gateway changed.


## 17 December 2026 — ODNA operational atlas

Implemented the documentation-first operational atlas in ONE, with process interfaces, activity pathways, element relationships, perspectives, exact source links, and opt-in transfer motion. Optional numeric observations use the same topology under `ONE-ODNA-OBS/1`, including simulated example values and session-only CSV/XLSX/JSON import/export. The original source explorer and problem investigation remain available. See [09](09_ODNA_Operational_Atlas.md). No controlled Word document, process definition, business register or gateway requirement was changed.
