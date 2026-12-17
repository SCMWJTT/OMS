# ONE Operating Model (ODNA) — semantic projection standard (pilot, v0.3)

## Design principle

**Author once, expose everywhere.** The approved Word document, process definition and company register are authoritative for their respective facts. The operating model is a read-only, reproducible projection of those sources and the selected company reality; it is not a second master data store, a new approval, a finding of nonconformance or evidence that work was done.

The purpose is to answer: what work is prescribed; who owns, performs or approves it; what risks and controls affect it; what information flows; what outcomes are intended; and what happened in the operation.

## ODNA operational element types (v0.3)

The machine-readable [ODNA type catalogue](odna-types.json) (`ONE-ODNA-TYPES/1`) is the shared vocabulary for the Operations Map and problem investigation. It groups every existing graph type into six customer-facing families. The IDs of existing graph types and their relationship meanings are unchanged.

| Family | Existing types | Why select them for an operational question? |
|---|---|---|
| Work and decisions | process, step, document activity | Locate the activity and explicit workflow, trigger, decisions, inputs and outputs. |
| People, assets and resources | role, duty, person, function, site, asset, safety-critical element | Identify who executes or enables work, where, and the resources/physical movement involved. |
| Information and systems | document, section, record requirement, artefact, application, management system, news | Locate the instruction, information inputs, records, system and handovers. |
| Risk and governance | risk, control, requirement, responsibility, approval, control statement | Identify related safeguards and approvals without implying compliance or causation. |
| Performance and value | objective, KPI, opportunity | Relate work to intended outcomes; use sourced measurements with unit, cohort, date, denominator and basis. |
| Events and improvement | event, action, change, improvement | Trace findings and relevant changes; distinguish reported results from verified and independently computed outcomes. |

The catalogue additionally describes projected features (stages, inputs/outputs, transfers, execution, measurement, learning). These do not create duplicate graph nodes or registers. Every feature retains an explicit source path; unknown values remain unknown. A material transfer is not a workflow sequence; costs, utility quantities and value allocation remain reserved until declared and supported. Candidate future types include capability, contractor, stakeholder, competency, durable instruction and evidence IDs, explicit barrier pathway, benefit, lesson and audit finding. Introduce them only when source evidence and operational use justify them.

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


## Problem-led investigation (V2 pilot)

Open the Operations Map and choose **Start investigation** (`#/odna-investigate`). A single reusable question — “Where is work waiting and what should we investigate?” — can be applied to any existing ONE-PRS/2 process. Select process, activity, site, case opening year and case revision. The default revision is the current model revision if present; otherwise the user sees all revisions. The activity diagram always displays the current model and flags historical scope.

1. Join the existing `<ledger>_cases` and `<ledger>_events` on an unambiguous case ID within the named process. Exclude unmatched/ambiguous cases and start/end markers. Keep repeated visits. Do not infer an event-to-asset link except from its joined case.
2. For each step, valid ordered arrival/start timestamps provide wait hours; valid ordered start/finish timestamps provide active hours. Report median, timed-visit count and total waiting visit-hours. Missing/invalid dates and unstarted waits are excluded, not treated as zero. Plant-local timestamps are compared as wall-clock time, without assuming timezone. Cases are selected by opening year; event arrival range is separately shown. Do not compare summed wait-hours to elapsed process lead time or convert them to profit without an explicit allocation model.
3. Rank step medians for the cohort without asserting a bottleneck cause. Partition measured waiting by logged reason (retain missing reason) and compare by recorded site. Show longest timed visits by case ID for examination. Reason codes are reported observations, not causal proof.
4. Reuse the Illustration Standard activity context and exact incident transfers. Expose risk paths via the explicit control register links; distinguish process-level risks. Include objectives and exact step-targeted CI records, their status, baseline/target/reported actual, verification date and linked MOC. Do not equate CI-register values with the presently selected cohort.
5. Propose a next *investigation*, not an approved action. Re-run the same map after authorized changes for comparable periods and scopes, considering control assurance and operational outcomes, not speed alone.

This read-only pilot uses the existing case ledger as its evidence source; it is not a generic root-cause engine, automatic diagnosis, new approval process or live plant monitoring. Simulated packs are prominently labelled. No controlled Word file or process definition needs to be revised for this feature.

## Operational atlas (V2)

The same six ODNA families and the existing source-defined graph support documentation-first system visualization. A company needs no event-log or KPI uploads to explore a process, its immediate or multi-level interfaces, its activities and typed direct relationships. The atlas preserves actual source direction, endpoint, declared payload and revision; it does not construct links between similar names. Reference registers are optional context and operational instance records are excluded from its documented topology. Numeric operational observations are a separate, validated layer following [ONE-ODNA-OBS/1](../data/ONE_ODNA_Observation_Standard.md). The existing case investigation stays a separate application of operational evidence.
