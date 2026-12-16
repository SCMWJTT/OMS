# ODNA — illustration, icon and standards development plan

**Date:** 16 December 2026
**Status:** Proposal only. No additional live code, data schema or publication rule changed by this archive.

## 1. Reuse the established framework

| Existing standard / asset | Current foundation | Recommended V2 change |
|---|---|---|
| [Icon Standard](../../standards/icons/ONE_Icon_Standard.md) and [registry](../../standards/icons/one-icons.json) | Organisation, OMS, management objects, records, systems, resources, energy equipment, transfer/decision, wait reasons, status | Use the actual registry keys in ODNA views; complete missing custom energy icons and only add keys for concepts not already represented |
| [Illustration Standard](../../standards/illustrations/ONE_Illustration_Standard.md) and [theme](../../standards/illustrations/one-diagram-theme.json) | Shared SVG/Word theme, existing flow, matrix, bow-tie, cycle, hierarchy, ladder and schematic rules | Extend scope to interactive web diagrams, flow/edge grammar, legends, label density, zoom, source drilldown and documented status semantics |
| [Process Data Requirement](../../standards/process-data/ONE_Process_Data_Requirement.md) | ONE-PRS/2, three timestamps, case/event ledgers, capacity, wait reasons, cost and value assumptions, confidence and source maps | Map typed ODNA links/flows to the existing step IDs and records; add optional structured IDs/units only if needed |
| [Data Standard](../../standards/data/ONE_Data_Standard.md) | Registers, KPI IDs, units, monthly values, data pack selection, source | Reuse source mapping and confidence; optional validated cross-process/facility flow datasets where the existing fields are insufficient |
| [Operating Model Standard](../../standards/operating-model/ONE_Operating_Model_Standard.md) | Source-driven object and relationship projection, revision-specific IDs, conservative extraction | Name ODNA, specify operational elements and edge semantics, add canonical identity and explicit transfer/evidence rules |
| [Document Standard](../../protocol/ONE_Document_Standard.md) | Established ODS styles, section IDs, role names, published requirements, control IDs, optional extraction pilot | Improve converter guidance and offer optional fields/structured references; do not expand mandatory gateway until a pilot demonstrates need |

The icon standard currently distinguishes families by container shape, glyph, badge and one colour dimension per view. Keep this grammar. Existing equipment keys (e.g. `eq.wellhead`, `eq.separator`, `eq.compressor`, `eq.pump`, `eq.pipeline`, `eq.tank`, `eq.column`, `eq.jetty`) often have generic placeholders marked “custom wanted”; these are priorities, not a reason to discard the registry. Extend via `build_icons.py`, not manually editing the generated catalogue. Reuse `flow.information`, `flow.material`, `flow.people`, `flow.handoff`, `mo.cost`, `mo.revenue`, `mo.profit`, etc. Add financial/utility transfer notation if actual sources justify it.

## 2. Diagram grammar proposal

- A process sequence arrow means explicit “next” or a decision branch, never a generic association.
- A typed transfer arrow identifies what crosses the interface; use existing icon keys and a short label.
- A dependency/control connector uses a distinct line style, direction and relationship label.
- Follow existing shape families, colour tokens, text and risk/status rules. If colour shows health or performance, do not use the same colour to encode flow category; use icon, label, stroke or separate views.
- Show labels on primary process/activity nodes for comprehension; detail can appear on click/hover. Keep the icon registry and diagram theme shared between Word and portal, with browser-specific accessibility and responsive layout.
- Distinguish prescribed model, observed data, assessed status, and missing/ambiguous information visually and textually.
- Provide source drilldown and a small context-specific legend. Accessible keyboard navigation and alt descriptions matter; do not rely only on colour.
- High-level facility maps are not engineering PFDs/P&IDs; never invent physical connectivity or process safety details. Link to controlled engineering diagrams where required.

## 3. Implementation sequence

| Priority | Work | Acceptance / evidence |
|---|---|---|
| 1. Reconcile standards | ODNA glossary, source/relationship/flow rules and visual language; inventory registry keys | One definition per concept; no competing standard or duplicated master data |
| 2. Connect existing process fields | Project explicit `flows`, inputs/outputs, lane roles, systems, artefact CRUD and targets into ODNA | Inspection flow S06 → S09 shows distinct crew and material transfers, S12 → anomaly process shown with source; no inferred links |
| 3. Industrial visuals | Apply registry/theme to new ODNA views; create reusable focused activity and stage maps with export/source drilldown | Visually consistent process, risk, role and information views; desktop/mobile inspection |
| 4. Overlay data | Link actual case/step events, capacity, wait/rework reasons, risk health and measured cost/targets | Explain wait vs working time, denominators, period, confidence and cost basis; missing data not silently zero |
| 5. Validate with another process | Test MOC (information-heavy) and one downstream/production example before broader rollout | Controlled decisions/loops preserved; physical, information and risk views clearly separated; document sources unchanged |
| 6. Improve adoption | Conversion assistant suggests missing operational elements for owner confirmation | No new mandatory publication gate without tested justification; audit trail, source IDs, no guessed facts |

Keep the five customer views of Operations, Work, Risk & Integrity, Efficiency, Improvement. The current implementation is a read-only pilot; do not turn it into a planner, ERP, process simulator or control system merely to elaborate the ontology. Test on existing ACE sources, then real partner/customer data with suitable governance.

## 4. Guardrails

- No wholesale re-modelling of the 20 existing process files. Preserve ONE-PRS/2 compatibility and existing snapshots.
- Do not assign a role, risk control, causal relationship, actual sequence or dollar benefit by fuzzy matching.
- No duplicate data entry for facts already maintained elsewhere; use extracts/mapping files and canonical IDs.
- Do not require detailed inputs/outputs/resources for every document paragraph. Work at a relevant operational granularity.
- No change to live publishing workflow, controlled Word documents or templates just to adopt the name ODNA.
