# ODNA — the missing link: product language and modelling grammar

**Date:** 16 December 2026  
**Status:** Product-language and technical vocabulary proposal. ODNA (Operations DNA) is the agreed name. The grammar and terminology below are proposals, not new mandatory publication rules.

## 1. The problem ODNA addresses

An OMS expresses how an organization intends to operate: policies, practices, procedures, engineering standards, control requirements and accountabilities. Operational systems record how work takes place: work orders, permits, production data, inspections, events, cost, delays and measured results.

The missing link is a common, source-linked description of the **operational elements and their relationships**. Documents describe separate pieces of a business; records describe its execution. ODNA connects these in the context of activities, assets, roles, risks, controls and operational objectives.

**ONE turns the knowledge contained in your documents into a connected understanding of your operation. ODNA links that understanding to operational evidence so performance and risk can be evaluated and improved.**

This is a useful proposition, not a claim that every existing OMS lacks a working connection to operations, nor that compliant documents alone reveal actual performance. ONE's currently deployed pilot extracts supported source structures and existing links. More explicit transfer, measurement and validation capabilities are proposed.

## 2. A useful DNA analogy

| Biological concept | ODNA parallel |
|---|---|
| DNA carries biological information | ODNA captures structured knowledge of how the business is intended to operate |
| Genes are functional units of hereditary information | Operational elements define identifiable activities, roles, rules, assets and resources |
| Genes function in combinations and context | Operational elements are connected; an activity depends on people, inputs, assets, information and controls |
| Regulation influences gene expression | Operating requirements, limits, authorities, capacities and controls constrain and guide execution |
| Gene expression contributes to observable traits in a particular environment | Execution of work produces observed outcomes; weather, equipment, staffing and other operating conditions affect them |
| DNA can be inherited/copied and changes can influence function | Controlled operating practices and ODNA patterns can be reused across sites and adapted under change control |
| Biological variation can help or harm | Operational changes can improve or worsen results; validate their effects with evidence |

The analogy is deliberately conceptual. Biological DNA does not contain a complete deterministic plan for every observable trait, nor does a business literally evolve like an organism. ODNA is intentionally maintained and revised. No change is assumed beneficial simply because it is modelled.

Avoid calling every object a gene, using clever genetic language for familiar records, or implying that ODNA alone knows the actual condition of a plant. Use the metaphor to explain the product; use industrial terminology to operate it.

## 3. A common customer-facing vocabulary

| Term | Definition | Example |
|---|---|---|
| **ODNA** | Connected operational knowledge of how a site or business is intended to function | The ODNA of an offshore production operation |
| **Operational element** | A distinct, identifiable component or fact used to describe an operation | Inspection activity, Area Authority, pipeline, control, deferral record |
| **Operational connection** | An explicit, meaningful relationship between operational elements | Inspection activity requires a permit |
| **Operational instruction** | A sourced obligation, rule, decision criterion or limit that governs an activity | The defined threshold governing deferral |
| **Operational pathway** | A purposeful sequence or transfer through connected activities; distinct from all other associations | Inspection planning → mobilisation → inspection → assessment |
| **Operational evidence** | A dated, sourced record/measurement of what occurred or a recorded assessment | A completed work order, elapsed time or control test |
| **Operational outcome** | An intended or observed result, with the distinction clearly marked | Inspection on time, availability, reduced delays, loss of containment |
| **ODNA pattern** | A reusable, recognisable arrangement of elements and connections | Controlled inspection deferral or readiness confirmation before mobilisation |

Use "Operational Elements" in the UI rather than "business objects". Use "Operations Map" for navigable visualization. Keep "Operating Model" as the underlying technical implementation until the agreed product rename is implemented. "ODNA language" refers to a controlled vocabulary and grammar, not a new programming language the customer has to learn.

### Communicate the customer journey with verbs

1. **Discover your ODNA** — convert documents, load registers, connect existing process definitions.
2. **Map your operation** — see activities, assets, responsibilities, interfaces and controls.
3. **Connect to reality** — link execution records and measurements that refer to those elements.
4. **Evaluate performance and risk** — identify supported deviations, waits, control weaknesses or opportunities.
5. **Improve and verify** — change the authoritative source or operational practice as appropriate; measure and verify its effects.

## 4. Codify a simple ODNA grammar

A language has nouns, verbs and context; operational meaning is carried by their combination. Model a **sourced operational statement**:

> **[Operational element] — [defined connection] → [operational element or typed value]**, with applicable conditions, source, status and time.

The statement is a machine-readable assertion or observation. This is not a demand to rewrite all documents as triples. ONE extracts what is explicit, asks for confirmation where needed and reuses registered IDs.

### Nouns: start with industrial operational elements

Activity/process/stage/decision, role/team/person, asset/equipment/site, resource/material/utility, information/record/system, requirement/approval/control, hazard/risk, performance measure/objective, event/action/change/improvement. Use the type-specific fields already described in [the operational structure proposal](02_ODNA_Process_Mapping_and_Visualisations.md). Extend only when the operational question requires it.

### Verbs: controlled connections (proposed preferred terms)

| Family | Connection | Example and meaning |
|---|---|---|
| Work | contains, precedes, branches_to | A process contains a step; a validated explicit branch leads to another step |
| Responsibility | owns, performs, approves | A role performs an activity; a distinct authority approves a decision |
| Resources | requires, uses, consumes, transfers | Activity uses equipment; distinguish allocation/physical transfer/consumption |
| Information | receives, creates, reads, updates, transfers | Activity reads a plan and creates an inspection report |
| Governance | governs, requires_evidence, applies_to | A controlled requirement governs an activity in its stated scope |
| Risk | exposes_to, addresses, verifies | A control addresses a recorded risk; evidence verifies a control test only where supported |
| Performance | measures, contributes_to | KPI measures an explicit outcome; distinguish contribution from quantified causality |
| Execution | instance_of, recorded_by, occurred_at | A case event is linked to the defined activity and its execution time |
| Learning | identifies, targets, changes, evaluates | Finding identifies a supported problem; improvement targets an activity and its effects are assessed |

Vocabulary mapping must preserve existing ONE-PRS/2, the current semantic link names and canonical register IDs. Introduce preferred labels through a mapping, not by silently changing historic meanings. Specify permitted subject/object types and direction, inverse display where useful, qualifiers and source rules per verb. Do not infer ownership from a mention, causality from an association, sequence from shared inputs, or effectiveness from a control's existence.

### Context: make a statement testable

- Identity: canonical type-scoped source ID (revision-specific locator when no durable statement ID exists).
- Context: site, asset, process step, applicability or operating condition where known.
- Modality: prescribed (must/should/expected), confirmed model, reported/observed execution, assessed status, or candidate requiring confirmation.
- Source: document/revision/section/block, process ID/step/field, register/key, or mapped operational system record; retain original wording and evidence.
- Time: revision/effective date, case/time period or assessment date as applicable.
- Measurement: value, unit, period, denominator/basis and confidence if a quantity or performance result is asserted.
- Unknown/ambiguous data: leave unknown; distinguish from "not applicable" and verified nonconformance.

## 5. Worked example — an existing ACE operational activity

Source: [ACE-AIM-PRS-001](../../processes/ACE-AIM-PRS-001.json), step S04, **Endorse deferral with safeguards**. The source model declares a deferral request as input, a deferral record with expiry as output, C-AIM-004 and C-AIM-010 as controls, and document references to ACE-AIM-PRA-001 section H008 and ACE-AIM-STD-002 section H618. It also declares creation of artefact B03 and reading B01 (the RBI plan).

```mermaid
flowchart LR
  I[Deferral request] -->|input| A[S04 Endorse deferral with safeguards]
  P[RBI plan] -->|reads| A
  R[Engineering practice and standard] -. source references .-> A
  C[C-AIM-004 and C-AIM-010] -. listed controls .-> A
  A -->|creates| O[Deferral record with expiry]
```

This local diagram is a prescribed view, not evidence of any actual deferral being executed or of a control's effectiveness.

The same operational elements can be displayed as a process map, a control relationship, an information flow or an approval context. When actual case records provide arrival/start/finish times, decisions, rework reasons, costs and outcomes, ONE can compare the prescribed activity against recorded execution. Exact scope, units and source evidence are essential. The source process model already includes much of the structure.

## 6. The product architecture in one sentence

**Documents describe operational intent. ODNA connects the knowledge. Operational records describe execution. ONE uses those connections to understand and improve the operation.**

ODNA is not a separate master data entry system. Maintain documents and process definitions in their existing authoritative locations, operational evidence in the existing data packs and system extracts, and keep each ODNA projection traceable. For future visualizations, use ODNA as the connectivity layer behind the existing icon/illustration theme and process data standards.

## 7. Next action

Codify a compact initial ODNA vocabulary (type definitions, permitted relationships, meanings, context and provenance) using the existing standards rather than creating a parallel ontology. Validate it against actual ACE inspection, MOC, operations and maintenance sources. In customer communications test the words “Discover”, “Map”, “Connect”, “Evaluate” and “Improve”. Do not make proposed terminology or fields mandatory until the pilot demonstrates that they improve clarity and do not duplicate maintained information.

No production code or active standard is altered by this proposal.
