# ONE Operating Model (ODNA) — semantic projection standard (pilot, v0.2)

## Design principle

**Author once, expose everywhere.** The approved Word document, process definition and company register are authoritative for their respective facts. The operating model is a read-only, reproducible projection of those sources and the selected company reality; it is not a second master data store, a new approval, a finding of nonconformance or evidence that work was done.

The purpose is to answer: what work is prescribed; who owns, performs or approves it; what risks and controls affect it; what information flows; what outcomes are intended; and what happened in the operation.

## Object vocabulary

| Family | Implemented types | Further types to model (not yet extracted) |
|---|---|---|
| Governance | document, section, requirement, responsibility, approval, record requirement, control statement, objective, management system | individual policy commitments, regulatory/legal obligation, external standard, decision right, exception, applicability rule |
| Work | process, modelled process step, document activity, process artefact, application | capability, business service, task template, handoff, resource, stakeholder, input/output contract, service-level agreement |
| Organisation | job role, OMS duty, person, function, site | external party, team, accountable/consulted/informed assignment, competency, qualification |
| Risk and integrity | risk, control, asset, safety-critical element | hazard, threat, consequence and barrier pathway as separately identified entities; risk acceptance, verification/test |
| Performance and change | KPI, event, action, change, improvement, opportunity, news | process case and occurrence, observation, measurement, learning record, audit finding, evidence artefact, benefit, lesson |

Object types are different from relationship types. Verbs express typed relationships (e.g. *contains step*, *named actor*, *relies on section*, *implements listed control*, *creates*, *reads*, *updates*, *tested control*, *failed control*, *targets step*). Descriptive semantic labels are intentionally conservative: a document reference is not proof of compliance, a role mentioned in prose is not an assignment, a register association is not a validated cause, and an event is not a risk.

## Three independent semantic layers

1. **Prescribed:** issued documents, structured models, requirements, expected records, authorities and targets.
2. **Observed / reported:** register events, change records, actions and news links, with date and source. A simulation pack is still simulated data; the projection inherits the selected pack.
3. **Assessed:** risk ratings, control health, KPI targets and improvement status as recorded. No new assessment or inference is made by the projection.

Future evaluation may compare these layers with explicit evidence and time windows. Never infer conformance from a missing event or an unverified edge.

## Identity and provenance

- Reuse canonical project IDs, scoped by object type (e.g. `risk:R-PAP-01`, `role:OPS-06`, `process:ACE-AIM-PRS-001`).
- Process steps and artefacts are scoped to their process: `step:ACE-AIM-PRS-001/S04`.
- Existing document sections are scoped by document number, revision and bookmark; each styled paragraph or supported table row is located additionally by zero-based block index and row index. These locations are revision-specific, **not enduring master IDs**.
- Source records retain document ID, revision, section bookmark and block/row index, process ID and step, or register name and record key. Links are deterministic; the reader keeps original source and comments unchanged.
- Links are valid only between existing objects. Missing and ambiguous identifiers are never silently replaced with guessed objects. The pilot only records certain unresolved explicit references; it is not a comprehensive quality audit.
- Do not merge applications by fuzzy name; process artefacts with the same name in different process definitions remain separate until governed canonical identifiers exist.

## Extraction and views in the pilot

| Source pattern | Projection | Constraint |
|---|---|---|
| ODS.ProcedureStep with visible consecutive numbering starting at 1 within one section | Local numbered flow | No edges between sections, no inferred conditional branching, no claimed end-to-end process |
| Five ODS binding styles | Individual requirement, responsibility, approval, record requirement and control statement nodes | Exact wording and locator; no inferred decomposition |
| Exact registered role followed by shall/must, labelled `Role: duty`, or a limited explicit verb in a numbered step | Named actor link | Unambiguous role/duty only; compound, passive or unrecognised subjects remain text |
| Table with explicit recognised activity/duty and role/owner column headings | Activity/role projection with all cells retained | Unordered; no RACI, sequence or inferred responsibility beyond the source |
| Control ID in the parsed ODS content control | Control statement-to-register relationship | A citation does not independently establish effectiveness |
| Existing process model steps, next, branches, lanes, artefacts, CRUD, commitments and document refs | Process navigation, source thread and typed graph | Branch labels retained; modelled state, not observed execution |
| Risk register threats, top event, consequences and explicit control links | Risk pathway / control view | A preventive control is allocated to a threat only if its threat text exactly matches after case/whitespace normalisation; all others remain risk-level. No causal or consequence assignment is inferred. |
| Registers, organisation and news explicit IDs and owner fields | Searchable typed relationships | Keep original register and record keys, do not infer causality or compliance |

The visualization framework consists of a reusable semantic graph and multiple projections: directional typed relationship explorer, local sequential flow, activity/role table, process stage view and risk pathway. A focused subgraph exports JSON using schema `ONE-OM/1`; the explorer is deliberately not a single unbounded graph.

## ODNA illustrations and declared operational transfers (v0.2)

ODNA (Operations DNA) is the user-facing name for this connected operational knowledge. The [ONE Illustration Standard](../illustrations/ONE_Illustration_Standard.md), shared diagram theme and icon registry define how its elements are presented. The semantic model owns no duplicated master records.

Project the existing ONE-PRS/2 `flows` array into typed transfer relationships, with from/to canonical step or process IDs, original category, carried item text, process ID, source field and array index. Preserve distinct transfers between the same pair. Do not synthesize an artefact ID from a name or equate transfer edges with next/branch edges. Reject unresolved endpoints from diagram generation and report the issue. The model's transfer collection preserves declared rows even if identical relationship edges are deduplicated.

The reusable activity view reads the declared inputs, outputs, lane, listed controls, document references, artefact CRUD, applications, constraints, modelled target and explicit next/branches. These fields describe prescribed context, not actual execution. Use the existing source IDs, retain unresolved listed references explicitly, and leave unknowns unknown. Transfer and activity projections are computationally derived from the same process data and graph as the explorer. Neither the process schema nor the publication gateway changes.

## Authoring changes: optional pilot, not a new publication gate

1. Keep the existing ODS styles and requirements for naming, tagging and control IDs.
2. Make procedural steps independently readable. Use an unambiguous numbered list (visible numbering starting at one) in each logical sequence, with an exact actor title where known. Do not number alternatives as though they are successive. Put branches, joins and loops in a controlled process model until an explicit structured transition format is agreed.
3. Where an activity allocation table is helpful, use explicit headers such as `Activity | Owner | Minimum frequency | Record` or `Role | Accountability`. The diagram does not add obligations to descriptive tables; binding requirements must still be in ODS binding paragraphs.
4. Use canonical control IDs, process ID + step ID, section bookmarks and role codes where available. Use approved risk, asset and other register IDs rather than approximate narrative names.
5. Leave absent data unknown; capture clarification questions in the conversion note. Do not add guessed owners, controls, branches or thresholds.
6. Next schema development: propose durable statement IDs (e.g. a content-control tag) with uniqueness and revision rules; a governed process-transition table; canonical stakeholder/application/artefact IDs; explicit threat/control/consequence links; competency, learning and event-evidence contracts. Pilot on real source documents before making any mandatory or changing the gateway/template.

The model is intentionally partial and can expand without rewriting existing documents or losing provenance.
