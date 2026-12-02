# ONE Data Standard

**Version 1.0 · 29 November 2026 · Owner: Cynmark Systems Limited (ONE)**

How a company supplies the data behind ONE's dashboards, news and infographics. The rule is the same as for documents: **ONE draws nothing that is typed into the website.** Every number, story and picture comes from a plain file in a known folder. Change the file, push it, and the site rebuilds with the new data.

The same files work for any company. ACE (the demo company) uses curated data; a real company fills the same files from its own systems, or by monthly entry, and the displays follow.

## 1 What this standard covers

| Part | Data | Drives |
|---|---|---|
| A | **Measures (KPIs)**: definitions, targets and monthly history | Wheel panel "Pulse", element pages, Performance |
| B | **Highlights**: achievements worth telling | Wheel panel "Wins", news page |
| C | **Watch items**: gaps and overdue items | Wheel panel "Watch" (worked out, no new files) |
| D | **News**: stories with pictures | News page, front-page strip, related pages |
| E | **Pictures in controlled documents** | Library reader |
| F | **Process data** | Process maps and ledgers (see the ONE Process Data Requirement) |

Registers (risks, controls, events, actions, MOC, documents) are in the pack's `registers/` folder. This standard does not change them.

> **Data packs (December 2026).** All the data files in this standard live inside a **data pack**, `packs/<pack>/`, and the active pack is named in `one.config.json` at the top of the repository (see `packs/README.md`). Paths below such as `kpi/kpis.csv` or `news/` are inside the pack folder; for the demo they are under `packs/ace-default/`. Before December 2026 these files were in `data/`, `company/news/` and `registers/`.

## 2 Where things live

```
one.config.json               names the active pack: { "active_pack": "ace-default" }
packs/
  README.md                   what a pack is and the list of packs
  <pack>/                     one complete reality, for example ace-default
    pack.json                 name, period, how it was made (hand-built or simulated), seed
    registers/                risks, controls, events, actions, MOC, documents, process ledgers, CI
    kpi/
      kpis.csv                one row per KPI: what it is, who owns it, where it comes from
      targets.csv             one row per KPI per year: the target and why it was set
      history/<KPI-ID>.csv    one file per KPI: one row per month (and site), appended
    highlights/
      <date>-<short-name>.md  one file per highlight
      images/                 pictures used by highlights
    timeline/
      moments.csv             one row per moment: what charts and dashboards annotate (Part G)
      briefs/<moment_id>.md   a short factual brief per moment
    news/
      <date>-<short-name>.md  a story written in Markdown (AI tools work well here)
      <date>-<short-name>.docx  or a story written in Word from the news template
      images/                 pictures for Markdown stories (Word stories carry their own)
standards/
  templates/ONE_News_Template.dotx   the Word template for news stories
  templates/ONE_News_Template.md     the Markdown template for news stories
```

## 3 Rules for every file

1. **Formats.** Tables are CSV saved as *CSV UTF-8* (Excel: File > Save As > CSV UTF-8). Stories and highlights are Markdown (`.md`) with a header block, or Word (`.docx`) from the ONE template. Pictures are JPG, PNG, WebP or SVG.
2. **Dates** are written `2026-11-24`; months are written `2026-11`.
3. **IDs never change and are never reused.** A KPI ID such as `SCE-DONE` keeps its meaning for ever. A retired KPI keeps its files.
4. **History is appended, not rewritten.** Add new rows at the bottom. To correct a past value, change the value and say why in the `note` column (for example "Corrected after the September allocation re-run"). Never delete a month.
5. **Names are people from the staff list**, written "Full Name — Job Title" exactly as in `company/ACE_People.csv`.
6. **One owner per file.** The owner keeps it current. The **OMS data champion** (defined in the ONE Process Data Requirement) checks that feeds arrive and fixes gaps.
7. **The build checks every file** and prints a short report (section 11). A file with a problem is left out of the site and named in the report; the rest of the site still builds.

## 4 Part A: Measures (KPIs)

### 4.1 `kpi/kpis.csv`: the definitions

| Column | Meaning | Example |
|---|---|---|
| `kpi_id` | Permanent ID, capitals and hyphens | `SCE-DONE` |
| `name` | Plain name | SCE maintenance and tests completed on time |
| `unit` | `%`, `count`, `rate`, `bbl/d`, `MMscf/d`, `weeks`, `TT$ million`… | `%` |
| `category` | Group for the Performance page | Asset integrity |
| `family` | `leading`, `lagging`, or blank for exposure data | leading |
| `oms_tag` | The OMS expectation the KPI evidences (1.1 to 10.5) | `6.5` |
| `element` | The element (the number before the dot); filled by the owner or left for the build | `6` |
| `owner` | Accountable person, "Name — Job Title" | Keisha Ramnarine — Maintenance & Integrity Manager |
| `better` | `up` or `down`: which direction is good | up |
| `scope` | `ACE` (company figure only) or `site` (a row per site, plus the company total) | ACE |
| `headline` | `yes` to show on the wheel panel for its element (2 to 4 per element) | yes |
| `chart` | `line` or `bar` | line |
| `decimals` | Decimal places to show | 1 |
| `frequency` | `monthly` (the only frequency in v1.0) | monthly |
| `source` | **Where a real company gets the number** | Maintenance system (CMMS) work orders |

### 4.2 `kpi/targets.csv`: targets and why they were set

A target is a company decision, not a benchmark. Every target says who set it, when and on what basis.

| Column | Meaning | Example |
|---|---|---|
| `kpi_id` | The KPI | `SCE-DONE` |
| `year` | The year the target applies to | 2026 |
| `site` | `ACE` for the company, or a site code | ACE |
| `target` | The target as people say it | ≥ 98 |
| `operator` | `≥`, `>`, `≤`, `<` or `=`; blank if the target is text only | ≥ |
| `value` | The number the operator compares against | 98 |
| `objective_id` | The objective it serves in `registers/OMS-REG-001_objectives.csv`, if any | OBJ-26-06 |
| `set_by` | Who set it | Dev Jaggernauth — VP Engineering & Projects |
| `set_on` | When | 2026-01-20 |
| `basis` | Why | Set at the January 2026 Management Review (OMS 10.5) after the Q4 2025 OMS audit |
| `amber_at` | Optional: the value at which the status turns amber instead of red | 95 |

**Status colours** (the only place red, amber and green are used, per the ONE Icon Standard):
- **Green**: the latest value meets the target.
- **Amber**: it misses the target but is on the good side of `amber_at`; if `amber_at` is blank, within 5% of the target value. A target of `0` has no amber: anything above zero is red.
- **Red**: anything else.
- **Grey**: no target for that year.

A new year's targets are new rows; last year's rows stay, so the site can show how targets moved.

### 4.3 `kpi/history/<KPI-ID>.csv`: one file per KPI

| Column | Meaning | Example |
|---|---|---|
| `month` | The month the value belongs to | 2026-10 |
| `site` | `ACE` for the company total, or a site code | ACE |
| `value` | The number, with no units or commas | 94.9 |
| `note` | Optional: corrections, explanations, a one-line story | Two SCE tests deferred for vessel availability |

- One file per KPI means each KPI owner can be handed their own file to keep up.
- **To add a month:** add one row per site at the bottom and push. The wheel, the element page and the Performance page change on the next build.
- **To try a "what if" in a demo:** change a value, push, and show the display change. Change it back afterwards with a note.
- Site KPIs (`scope = site`) carry a row per site **and** an `ACE` row for the company total. Company-only KPIs carry `ACE` rows only.

### 4.4 Adding a KPI

1. Add a row to `kpis.csv`, including `source` (how a real company gets it) and `oms_tag`.
2. Add its targets to `targets.csv`.
3. Create `history/<KPI-ID>.csv` with the header `month,site,value,note` and as much history as exists.
4. Set `headline` to `yes` if it should appear on the wheel panel. Keep 2 to 4 headline KPIs per element.

### 4.5 Getting the data in a real company

| Kind of KPI | Usual source | Usual method |
|---|---|---|
| Production and sales | Production accounting, allocation system | Monthly export after month-end close |
| Safety and environment | Incident management system | Monthly export of classified events, counted by type and site |
| Integrity and maintenance | CMMS, inspection system | Monthly export of work orders: planned, done on time, overdue |
| Change, deviations, actions | MOC, deviation and action tools | Month-end counts of open, overdue and closed |
| People | HR and training systems | Month-end snapshot |
| Assurance | Audit programme, action tracker | Month-end counts |
| Documents | ONE itself | Worked out by ONE from the library |

Where no system exists, the KPI owner enters the month's value by hand. ONE shows the KPI with a **data confidence** mark (section 10) so nobody mistakes a hand-kept number for a system figure.

## 5 Part B: Highlights

A highlight is an achievement worth telling: a target met, a problem fixed, a milestone. One Markdown file per highlight in `highlights/`.

```markdown
---
title: SCE completion back above 94%
date: 2026-11-05
element: 6
importance: 2
kpi: SCE-DONE
before: 86.6
after: 94.9
process: ACE-AIM-PRS-001
doc: ACE-AIM-STD-001
site: PAP
image: sce-recovery.svg
---
One or two short sentences. Who did it and what changed.
```

| Field | Required | Meaning |
|---|---|---|
| `title`, `date`, `element` | yes | What, when, which element it belongs to |
| `importance` | yes | 1 = lead, 2 = normal, 3 = minor |
| `kpi`, `before`, `after` | no | Shows the change as a before-and-after figure, in the KPI's unit |
| `process`, `doc`, `site`, `ci`, `event` | no | Links to the related process, document, site, improvement item or event |
| `image` | no | A picture in `highlights/images/`; if none, ONE shows the element icon |

## 6 Part C: Watch items

Watch items are **worked out by ONE**; nobody writes them. For each element ONE lists:

| Watch item | Taken from |
|---|---|
| Expectations not yet written into documents | The library (Gaps) |
| Overdue actions | `registers/INC-REG-001_actions.csv` (in the pack) (due date passed, not closed) |
| Controls degraded or failed | `registers/RSK-REG-002.csv` (`health`) |
| Headline KPIs at red | Part A |
| Documents past their review date | `registers/DOC-REG-001.csv` |
| Risks above appetite | `registers/RSK-REG-001.csv` |

A real company gets this from the same registers once they are filled.

## 7 Part D: News

News stories make the site worth visiting. They are written by people (or drafted with AI tools and checked by people), dropped in the pack's `news/` folder, and laid out by ONE.

### 7.1 A story in Markdown

Copy `standards/templates/ONE_News_Template.md`, rename it `<date>-<short-name>.md` (for example `2026-11-20-pommerac-pig-run.md`) and fill it in.

```markdown
---
title: Pommerac A pipeline back to full confidence
standfirst: The September pig run gave the integrity team the full picture of PL-101.
date: 2026-11-20
importance: 1
keywords: [pipeline, integrity, Pommerac A, pigging]
site: PAP
element: 6
links: [KPI:INSP-DONE, DOC:ACE-AIM-STD-001, PRS:ACE-AIM-PRS-001, EV:EV-2026-210]
image: pommerac-dawn.svg
caption: Pommerac A at first light.
author: Ryan Ramsaran — Technical Writer
expires:
---
The story, in short paragraphs. **Bold** and *italic* work, and so do lists and [links](https://example.com).

> A quote can be written like this. — Name, Job Title
```

| Field | Required | Meaning |
|---|---|---|
| `title` | yes | The headline: short, plain, no more than about 70 characters |
| `standfirst` | no | One sentence under the headline that says why it matters |
| `date` | yes | Publication date. Stories dated in the future wait until that date |
| `importance` | yes | **1 = lead story** (large, top of the page), **2 = feature** (medium card), **3 = brief** (one line in the side column) |
| `keywords` | no | Words for search and for grouping, in square brackets |
| `site` | no | A site code (PAP, CHB, SAP, CPF, LND, PLB, HOF) so the story also shows on that site's page |
| `element` | no | 1 to 10, so the story also shows on that element's panel and page |
| `links` | no | Related things: `KPI:<id>`, `DOC:<number>`, `PRS:<number>`, `EV:<event>`, `CI:<item>`, `RISK:<id>`, `PERSON:<employee id>` |
| `image` | no | A picture file in `news/images/`. If none, ONE uses the element's colour and icon |
| `caption` | no | The picture caption |
| `author` | no | "Name — Job Title" |
| `expires` | no | A date after which the story moves to the archive |

### 7.2 A story in Word

Create a new document from `standards/templates/ONE_News_Template.dotx`. The template has:
- a **story card** table at the top (date, importance, keywords, site, element, links, author, expires): fill in the right-hand column only;
- styles for the **Headline**, **Standfirst**, body text, **Quote** and **Caption**.

Paste pictures straight into the document (Home > Paste, or Insert > Pictures) and put a Caption line under each. **The pictures travel inside the Word file**; there are no separate image files to look after. Save it as `<date>-<short-name>.docx` in the pack's `news/` folder.

### 7.3 Pictures for stories

- Landscape, at least 1200 pixels wide. ONE shrinks large pictures automatically.
- Only pictures the company owns or may use. For the ACE demo, only illustrations or pictures with no real people, brands or places that can be identified.
- File names in lower case with hyphens: `pommerac-dawn.jpg`.

### 7.4 How ONE lays out the news

- The **lead** story (importance 1, newest) takes the top of the page; features fill a grid; briefs run down the side.
- The front page shows the three newest stories of importance 1 or 2.
- A story with `element` also appears on that element's panel; one with `site` on that site's page; one with `links` on the linked pages.
- **Automatic cards** sit between written stories. ONE writes them from the data: "Days since the last lost time injury", "Crude production last month", "MOCs closed this month". They need no files.

## 8 Part E: Pictures in controlled documents

Pictures in controlled documents follow the **ONE Illustration Standard** (`standards/illustrations/`). In short:

1. **Diagrams and charts go inside the Word file as SVG** (vector), in line with the text at full text width, with a numbered caption below (*Figure n*) and alt text. ONE takes them out of the Word file by itself at every build and shows the SVG; nobody extracts or uploads anything.
2. **Photographs stay outside the Word file.** The document holds the standard placeholder named `IMAGE-NNNN`. The photograph is saved as `finals/images/IMAGE-NNNN.jpg` and listed in `finals/images/image_register.csv`. At the next build ONE shows the photograph where the placeholder is, with the same caption and number. Until then the placeholder shows.
3. **Tables** carry a numbered caption above (*Table n*).
4. **Word drawings, SmartArt and embedded charts** are not used. Convert them to SVG before issue. Until then ONE shows "Figure available in the Word document".

In the library reader every figure and every table opens **collapsed**, as a single bar with its caption, so the text reads cleanly. Click a bar to open it; use "Open all figures and tables" to open them all.

The ONE Document Standard (section 9A) and the draft ACE-DOC-STD-002 Rev 02 (section 10) carry these rules.

## 9 Part F: Process data

Process data follows the **ONE Process Data Requirement** (`standards/process-data/`): cases, step events, capacity, scenarios and value assumptions, with a mapping file per process. It follows the rules in section 3 of this standard: CSV UTF-8, ISO dates, append-only logs with corrections noted, one owner per file, and a build check. Process KPIs (cycle time, waiting share, rework) are worked out from the event logs. A process KPI that management wants on the wheel is added to Part A as a normal KPI with `source: worked out from BPM-LOG-<process>`.

## 10 Part G: Timeline (moments and briefs)

The timeline is how ONE explains what the numbers are doing. Every chart, dashboard and process page can mark the moments that bear on it, and a marker opens the brief or the story. The format is the same for a real company (its own events, decisions and announcements) as for a simulated pack.

**Where:** `timeline/moments.csv` and `timeline/briefs/<moment_id>.md` inside the pack.

### moments.csv

| Column | What it holds | Example |
|---|---|---|
| `moment_id` | `MOM-<year>-<nnn>`, never reused | `MOM-2026-014` |
| `date` | The day it happened | `2026-07-14` |
| `type` | `incident`, `operations`, `improvement`, `milestone`, `warning`, `people`, `company`, `market` | `incident` |
| `importance` | 1 (minor) to 3 (major) | `3` |
| `tone` | `good`, `bad` or `neutral` | `bad` |
| `site` | Site code, or `ACE` for the company | `PAP` |
| `element` | OMS element number (1–10), where it applies | `4` |
| `title` | One line | `Pinhole leak on PL-101` |
| `summary` | One or two sentences, facts only | |
| `links` | Records it bears on, `TYPE:ID` separated by `; ` (`KPI:`, `PRS:` process, `EV:` event, `RSK:` risk, `MOC:`, `CI:`, `DOC:`) | `EV:EV-2026-161; RSK:R-PAP-01; KPI:PROD-OIL` |
| `brief` | Path of the brief | `timeline/briefs/MOM-2026-014.md` |
| `source` | Where the moment came from: `plant` (scenario storyline), `scenario` (a visible scenario change), `event` (a serious recorded event), `kpi` (a headline measure crossing its target and staying there three months), `news` (written by people) | `plant` |
| `story` | The news story written from it, if any (`news/<file>`) | |

### Briefs

A brief is Markdown with the same front matter keys as the row. The body states what happened, the figures around it (the linked measure three months before, the month itself and three months after), and the records involved. In a simulated pack a closing section, **Behind the scenario**, gives the cause the scenario planted and where ONE should show it. That section is the answer key: it is for the guides and checks, and is never shown as company news.

### How the site uses it

- **Annotations:** a chart for a KPI, process, risk or site shows a marker for every moment whose `links` include it (or whose `site` matches), on its date.
- **News:** a story in `news/` names its moment (`moment: MOM-2026-014` in its front matter). The timeline row then carries the story's file in `story`.
- **Guides:** the scenario guides walk through the moments in date order.

## 11 Data confidence

Every KPI shows a confidence mark, so a hand-kept figure is never mistaken for a system figure:

| Mark | Rule |
|---|---|
| **High** | Comes from a named system (`source` names one); the latest month is no more than 45 days old; no gaps in the last 12 months |
| **Medium** | Hand-entered, **or** one gap in the last 12 months, **or** the latest month is 46 to 75 days old |
| **Low** | Anything less |

Audit: the OMS auditor (element 10) samples KPI values back to their source each year, and checks that targets have a recorded basis.

## 12 The build check

The build prints one line per area, for example:

```
Data packs: 60 KPIs, 60 history files, 4,216 rows, 46 targets: OK
Highlights: 6 files read, 0 problems
News: 9 stories read (8 Markdown, 1 Word), 11 pictures, 0 problems
Document pictures: 4 found in 1 document, 2 shown, 2 skipped (cover)
Photograph slots: 30 in documents, 4 filled from finals/images, 26 still showing the placeholder
```

A problem names the file and the fix ("packs/ace-default/news/2026-11-20-pig-run.md: importance must be 1, 2 or 3"). That file is left out of the site; the rest of the site builds.

## 13 Setting ONE up for a new company

1. Agree the KPI list with management: 2 to 4 headline KPIs per element, each with an owner and a `source`.
2. Record this year's targets with their basis (usually the management review).
3. Load as much monthly history as exists (24 months is ideal), one file per KPI.
4. Name the OMS data champion and the monthly deadline (for example the 10th working day).
5. Agree who writes news, and how often (a lead story every two weeks keeps the site alive).
6. Pick the first highlights from last year's achievements.
