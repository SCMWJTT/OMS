# ONE ODNA Observation Standard — pilot v1.0

**Schema:** ONE-ODNA-OBS/1 · 17 December 2026

This optional overlay enables an organization to add evidence to an existing documentation-derived ODNA map. It does not replace the ONE Document Standard, ONE Data Standard, process ledger or company register. The pilot imports a local file for display in the current browser session; it does not persist, write to company registers, or upload it. It has no mandatory operational-data requirement.

## Common row format

CSV uses a header row; XLSX uses an `Observations` worksheet with identical headers; JSON uses `{"schema":"ONE-ODNA-OBS/1","observations":[...]}` (an array is also accepted). Use plain cell values; no formulas. Format period dates as text YYYY-MM-DD and process revisions as text, including leading zero. Download a valid scoped example from the atlas.

| Field | Meaning |
|---|---|
| odna_id | Exact existing type-scoped model element ID (e.g. `step:ACE-AIM-PRS-001/S06`) or revision-specific transfer ID (`transfer:ACE-AIM-PRS-001#2`, one-based source flows index). |
| metric | Name of a separately defined observation, e.g. Equipment payload, Median active duration, Scenario activity cost. |
| value | Finite numeric value, including zero; blank is not zero. |
| unit | Explicit unit, e.g. kg, people, h, USD, %. |
| period_start / period_end | ISO calendar dates for the observation scope. Start must not exceed end. |
| kind | `reported` (operationally supplied; not automatically verified), `simulated`, or `planned`. |
| source | Source record/system, extraction or scenario identifier. |
| basis | Measurement basis, denominator, site/cohort/applicability or scenario assumption. |
| revision | Mandatory for transfer IDs and must match the defining process revision. For process/step nodes it is optional but must match if present; other nodes already have their stable/scoped identity. |

No arbitrary formula, new node, new link or causal conclusion can be specified via this overlay. Observation identity is ID + metric + unit + period + kind + revision. Duplicated identities and unknown IDs reject the file. File limit 5 MB, 30,000 observations; maximum field length 1,000 characters. XLSX support is limited to the documented worksheet and plain values, with safeguards on compressed components. Errors are shown before replacing a previously loaded valid set.

## Semantics

- Data values annotate, never change the model topology. The user chooses a metric, unit and kind; different periods or records on the same node are not summed (the inspector lists individual records).
- UI examples include timing and visits computed from existing case/event ledgers for the current process revision; explicit one-campaign simulated crew count, equipment kilograms, activity/campaign costs and control-check percentage provide additional illustrative evidence. The assumptions are named and not reported results.
- Quantities on a declared transfer do not imply frequency, speed or physical plant connectivity; monetary cost on an activity is not a financial transfer. Financial/utility flows require explicit declared source connectors.
- Future versions can add typed time-series, categorical condition, dated events, measured flows, financial allocation, replay and approved persistent data-pack ingestion. The pilot is intentionally numeric and read-only.

## Example

```csv
odna_id,metric,value,unit,period_start,period_end,kind,source,basis,revision
transfer:ACE-AIM-PRS-001#2,Personnel transferred,4,people,2026-11-01,2026-11-01,simulated,Illustrative ODNA scenario,One hypothetical mobilisation,02
step:ACE-AIM-PRS-001/S06,Scenario activity cost,6500,USD,2026-11-01,2026-11-01,simulated,Illustrative ODNA scenario,One hypothetical campaign,02
```

These are demonstration assumptions, not historical ACE results. Use a current exact ODNA ID/revision for actual imports.
