# ODNA illustration framework — V2 implementation record

**Date:** 16 December 2026
**Status:** Implemented on the V2 review branch; not deployed by this change.

## Purpose

An operator should not have to interpret a global graph or create a different drawing for each operational question. The existing ONE illustration standard now encompasses ODNA diagrams that are generated from connected operational knowledge: the existing approved documents, process models and company data. The same elements can appear in a work view, a transfer map, a risk view or an activity context.

The management system describes intent; the ODNA model identifies the components and explicit connections; the illustration framework chooses the appropriate visual representation. Operational records can later supply measured overlays.

## What changed

| Artifact | Change |
|---|---|
| [ONE Illustration Standard v1.1](../../standards/illustrations/ONE_Illustration_Standard.md) | Added ODNA rendering pipeline, operational view catalogue, distinct arrow semantics, interactive diagram rules, source/provenance and evidence guardrails |
| [Diagram theme](../../standards/illustrations/one-diagram-theme.json) | Added machine-readable `ONE-ODNA-ILL/1` node icons, connection styles and view modes inside the existing theme |
| [ONE Icon Standard](../../standards/icons/ONE_Icon_Standard.md) | Defined ODNA primary node labels and registry usage without new competing icon families |
| [Operating Model (ODNA) Standard v0.2](../../standards/operating-model/ONE_Operating_Model_Standard.md) | Defined exact source-driven transfer relationships and prescribed activity context |
| [ODNA model](../../portal/src/operating-model.js) | Project existing process model `flows` into typed transfers (from, to, type, carried item, field index/source), distinct from execution sequence; retain unresolved reference issues |
| [ODNA illustration kit](../../portal/src/odna-illustrations.js) and [CSS](../../portal/src/odna-illustrations.css) | Reusable transfer map and activity context projections/renderers using the shared icon registry and theme |
| [Portal explorer](../../portal/src/operating-model-ui.js) | Added selectable transfer categories and per-step activity context; existing work, risk and document projections remain; user-facing title ODNA Operations Map |
| [Tests](../../portal/build/tests/operating-model.test.js) | Verify grammar icon keys, transfer provenance, exact endpoint resolution, multiple transfers, cross-process handover, filter, no inferred sequence and activity context |

No new mandatory document styles, process-schema fields, financial values, revised process models or changes to controlled Word documents. Existing static Word illustration scripts remain authoritative.

## Operational diagram language

- Work sequence: explicit next/branch only, solid orange arrow; preserve choices and loops.
- Information: dashed arrow and registered information icon.
- Physical material/equipment: solid arrow and registered material icon.
- People: dotted arrow and people icon; physical movement is not the same as a lane assignment.
- Requirement/control/dependency: contextual relationship, not a work sequence or a material movement.
- Financial/utility lines are specified for future explicit data, not manufactured by the pilot.

Activity context: source-defined inputs → named activity and actor → outputs, with requirements, controls, limits, artefacts and applications in labelled groups. "Not stated" is different from none.

## Demonstration on existing ACE data

ODNA now projects all 78 explicit declared transfers in the 20 existing mapped processes. The operating-model graph has 5,693 nodes and 12,151 relationships for the selected Steady Operator pack; relationship count is not a customer benefit metric.

In Inspection Planning and Execution, the map shows the two separate transfers from S06 to S09: NDT crew by helicopter, and NDT equipment by supply boat. It also shows the inspection report transfer to assessment, the anomaly handover to a different process, and the update of RBI history for the next cycle. Filter by information, material/equipment or people. Selecting S04 displays the deferral request, deferral record with expiry, lane role, explicitly listed controls, source references, constraints and artefact usage.

These views are prescribed/modelled, not observed movement or proof of compliance.

## Verification

- Full repository build succeeds, including document parsing and data packs.
- Existing semantic model tests and optional ACE snapshot assertions pass.
- New grammar/projection/render tests pass; mocked DOM integration verifies transfer filter and activity context, plus existing document, risk and duty views.
- JavaScript syntax checks pass.
- Full browser-based responsive and visual inspection is still required; the local browser binary is unavailable.

## Next steps

1. Extend facility-level views only when authoritative plant/asset connectivity is available; never invent engineering diagrams.
2. Complete custom upstream and downstream equipment icons already requested in the Icon Standard.
3. Add measured efficiency, resource/cost and verified improvement overlays based on existing case/step ledgers, capacity and value assumptions.
4. Extend richer cross-process information/artefact links with confirmed canonical IDs rather than name matching.

Until review and deployment, the live site remains on the previous implementation.
