# ONE Portal

The web view of the ACE One Management System. **Nothing in it is typed in by hand**: the build reads the Word documents in `finals/` and `manuals/`, the data in the active pack (`packs/<pack>/`, named in `one.config.json`: registers, KPIs, highlights, news), the people list in `company/` and the rules in `protocol/`, and draws every page from them.

## Open it
- **On your computer:** open `portal/dist/index.html` (double-click). No server or installation is needed; everything is inside that one file.
- **Online:** https://oms.cynmark.app (once GitHub Pages and the domain are switched on — see below).

## How it stays up to date
Every time a document, data pack, company or portal file changes on `main`, the GitHub Action `.github/workflows/portal.yml` checks the documents against the ONE Protocol, rebuilds the portal and publishes it. Nobody edits the website.

## One-time setup for oms.cynmark.app
1. GitHub: repository **Settings > Pages > Build and deployment > Source: GitHub Actions**.
2. Your DNS provider for cynmark.app: add a **CNAME** record: name `oms`, value `scmwjtt.github.io`.
3. GitHub: **Settings > Pages > Custom domain**: `oms.cynmark.app`, then tick **Enforce HTTPS** when it becomes available.

## Pages
OMS wheel (with timeline) · Requirements explorer · Gaps · Risks (matrix with timeline, bow-tie per risk) · Controls · Technical authority · Library and reader · Processes (MOC swimlanes with the last 30 changes) · Performance · Search.

## Files
| Path | What it is |
|---|---|
| `src/index.html`, `src/style.css`, `src/app.js` | the portal source |
| `build/build.js` | reads the repository and writes `dist/` |
| `build/packs.js` | reads the data packs (KPIs, highlights, news), checks them, and takes pictures out of Word files |
| `dist/media/` | pictures taken from the Word documents and news stories at every build (never edited by hand) |
| `dist/index.html` | the built portal (self-contained) |
| `dist/one-data.json` | the data the portal draws from |

## Comments and suggested edits (v2)

Anyone viewing a document can point at a paragraph and add a comment or a suggested edit. Notes stay beside the document, never in it, until the owner acts:

1. The owner ticks "I am the document owner" (demo switch until staff sign-in exists) and accepts or rejects each edit.
2. "Download for Word" writes the accepted edits into the original Word file as tracked changes, with the author and date, and adds open comments as Word comments. Control ID fields are kept as they are.
3. The owner reviews in Word, issues the new revision and puts it in `finals/`. The site rebuilds itself.

All notes across all documents are listed under "Comments and edits" (`#/review`).

Notes are stored by the ONE API, a Cloudflare Worker with a D1 database at `https://oms-api.cynmark.app` (code in `worker/`, deployed by `.github/workflows/worker.yml`). If the API cannot be reached, the portal keeps notes in the browser and says so.


## Operating model (pilot)

Open `#/operating-model` to explore typed operational elements across the active pack. Document readers include source-derived numbered flows and role/activity tables when detected; risk and process pages link into the same model. All views are derived from ONE's existing parsed content. No separate graph database or duplicate authoring is needed.

- `src/operating-model.js`: pure, deterministic semantic projection (also usable in Node).
- `src/operating-model-ui.js` and `src/operating-model.css`: explorer and reusable source-derived views.
- `../standards/operating-model/ONE_Operating_Model_Standard.md`: vocabulary, provenance, limitations and optional document-authoring pilot.
- After building: `node portal/build/tests/operating-model.test.js` verifies source anchoring, explicit sequencing and graph consistency. Add `--ace-baseline` to verify the current ACE MOC, asset integrity and pipeline worked examples; these snapshot assertions are not a publication gate.


### ODNA operational illustration views (V2)

The existing `#/operating-model` route is now labelled ODNA Operations Map. Its stage view, explicit transfer map and focused activity context are projections of ONE-PRS/2 and the semantic graph, not separately authored diagrams. The transfer view groups declared from/to endpoints and can filter by category (information/material/people); clicking a step opens its input-work-output context, including listed role, control and document links, records and stated targets.

`standards/illustrations/one-diagram-theme.json` provides the shared ODNA grammar; the existing icon registry supplies visual symbols. `src/odna-illustrations.js` and `src/odna-illustrations.css` implement reusable projections/rendering. The Word illustration kit and existing process map/ledgers remain unchanged.


### ODNA problem investigation

Use **Start investigation** on `#/operating-model` or open `#/odna-investigate`. Select any mapped process, its activity, site, case opening year or revision. The default is inspection mobilisation, but all mapped processes use the same source-derived investigation: historical issue where a CI record is explicitly connected, measured waiting rank and reasons, focused activity and transfer diagrams, related risk and objectives, longest case visits and linked improvements/MOC. The type selector in the Operations Map is grouped by the six ODNA families; the investigation includes the full feature catalogue.

`src/odna-investigation.js` computes scoped measures and context from existing model and case/event logs; `src/odna-investigation-ui.js` draws the five-stage investigation. `standards/operating-model/odna-types.json` is the machine-readable type vocabulary. All calculations are read-only, with source IDs, denominators, scope, missing-data handling and simulation labels. Reuse the existing CI and MOC records to authorize and verify actual changes.


### ODNA operational atlas (V2)

The primary ODNA navigation now opens `#/odna-map`. Start with a process interface map, drill into the activity map or element relationships, search for any model element, select a relationship perspective, expand the connection scope, and optionally include reference registers. Select **Animate transfers** to illustrate the exact declared transfer direction; it is not a timed replay. The source explorer (`#/operating-model`) and investigation (`#/odna-investigate`) remain available.

Choose **Demo observations** to overlay scoped measures derived from the selected data pack, plus explicitly simulated example transfer amounts, campaign costs and control checks. Alternatively download a scoped sample CSV/XLSX/JSON and import it with **Imported data**. Validation is atomic and local to the browser session; it can only annotate existing ODNA IDs and revision-scoped declared transfers. No new source graph, persisted company data, or network upload is created. See [ONE-ODNA-OBS/1](../standards/data/ONE_ODNA_Observation_Standard.md). The build includes the local JSZip browser distribution when installed; the existing JSZip library CDN is a fallback in trimmed development environments.
