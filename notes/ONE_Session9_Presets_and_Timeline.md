# ONE Session 9: five presets and the timeline

2 December 2026. Branch `presets`. Step 2 of the preset plan. Steps 3 (preset picker under Company, per-preset data files, chart markers) and 4 (the guides) follow.

## What was built

| Item | Where |
|---|---|
| Timeline: moments and briefs for every simulated pack | `sim/engine/timeline.py`; `packs/<pack>/timeline/` |
| Timeline format written into the Data Standard (Part G) | `standards/data/ONE_Data_Standard.md` |
| Timeline for the hand-built pack from its news and highlights | `sim/timeline_from_news.py`; `packs/ace-default/timeline/` |
| Four contrasting scenarios, plus visible moments added to the baseline | `sim/scenarios/drifting.json`, `recovery.json`, `cost-cutting.json`, `growth.json`, `baseline.json` |
| Five preset packs | `packs/ace-sim-baseline` (Steady, default), `ace-drifting`, `ace-recovery`, `ace-cost-cutting`, `ace-growth` |
| Common random numbers: every module gets a fresh stream each month, so presets differ by their scenario, not by luck | `sim/engine/util.py` |
| Lanes can stretch 20% (overtime, reprioritising) and absorb bursts over a longer window | `sim/params/ace-baseline.csv` (`lane_headroom`, `lane_window_tasks`) |
| Spec v0.4; engine 0.3.0; shared seed 42 | `standards/simulation/`, `sim/VERSION` |

## The presets at a glance (2026, January to October)

| | Steady | Drifting | Recovery | Cost-cutting | Growth |
|---|---:|---:|---:|---:|---:|
| Crude oil (bbl/d) | 6,078 | 5,680 | 6,331 | 6,013 | 6,725 |
| Operating cost (TT$ m a month) | 70.4 | 71.2 | 70.6 | 64.1 | 73.8 |
| Lifting cost (US$/boe) | 26.4 | 30.7 | 25.7 | 24.2 | 25.0 |
| Workload above staffed capacity (FTE) | 0 | 0 | 0 | 0.8 | 2.2 |
| PM compliance | 90% | 85% | 95% | 87% | 91% |
| Training compliance | 93% | 88% | 96% | 86% | 87% |
| Competence (safety-critical roles) | 88% | 85% | 90% | 82% | 82% |
| Near misses recorded | 176 | 150 | 184 | 210 | 233 |
| Stop-work cards | 44 | 28 | 46 | 38 | 40 |
| Permit non-conformances a month | 7.6 | 15.7 | 11.9 | 14.0 | 26.3 |
| Overdue actions | 7.3 | 12.6 | 7.9 | 10.5 | 9.5 |
| Tier 1 / Tier 2 events | 0 / 0 | 1 / 4 | 0 / 1 | 0 / 1 | 0 / 2 |
| TRIR | 0.3 | 0.9 | 0.2 | 0.7 | 0.6 |
| Oil spilled (bbl) | 16 | 60 | 14 | 10 | 19 |

**Process maps, share of cases closed by their due date (July 2025 to October 2026):**

| Process | Steady | Drifting | Recovery | Cost-cutting | Growth |
|---|---:|---:|---:|---:|---:|
| Permit to Work | 98% | 93% | 94% | 63% | 14% |
| Contractor Pre-qualification | 91% | 84% | 93% | 58% | 33% |
| Offshore Trip Planning | 91% | 92% | 87% | 71% | 77% |
| Document Publication | 98% | 93% | 92% | 47% | 64% |
| Well Handover | 85% | 77% | 83% | 54% | 41% |
| Management of Change | 78% | 65% | 57% | 65% | 69% |
| Maintenance Planning | 89% | 81% | 86% | 78% | 84% |
| SCE Deviation | 99% | 98% | 99% | 93% | 78% |
| Emergency Drill | 97% | 94% | 92% | 82% | 69% |
| Allocation and Custody Transfer | 96% | 83% | 96% | 60% | 88% |

## How to read them

- **Drifting:** the trap is that it looks fine for a year. Recorded near misses and stop-work cards *fall* (culture), audits find *less* (lighter audits), while PM compliance, training, competence and overdue actions quietly worsen. The truth files show the true near-miss count rising. The Tier 1 release in June 2026 is the consequence.
- **Recovery:** the fire in February 2025, then everything ONE wants to see: more reporting, more stop-work, deeper audits finding more, PM and training up, actions closed. MOC slows (57% on time) under the surge of changes from the investigation.
- **Cost-cutting:** costs genuinely fall (lifting cost the lowest of all), but the processes pay: permits, documents, allocation and pre-qualification queue as Area Authority, Technical Authority and contractor hours are cut. The cheaper inhibitor contract brings the leak forward to May 2026.
- **Growth:** production up 10%, but the same staff: a staffing gap of two people, competence diluted, permit non-conformances three times steady, and permits, pre-qualification and well handovers clogged.

## Checks

- Steady (the default): 25 of 25 against the reference, 19 of 20 processes on design.
- The other four are *meant* to differ from the reference; their process tables (13–17 of 20) show where the strain falls.
- Each preset is reproducible (same files on a re-run), and all five are identical through 2024.
- The site builds on each preset.

## Known limits

- Calibration ranges for rare events (Tier 2, recordables) can miss by luck.
- Briefs show figures for the linked measure only; incident briefs would read better with production and site figures too.
- The CI register is still copied from the reference (simulation stage 5).
- The site does not read `timeline/` yet (step 3).

## To view a preset now

Edit `one.config.json` on GitHub and change the pack name (for example `ace-drifting`). The picker under Company replaces this in step 3.

## Session 10: news writer and preset picker

- **News writer** (`sim/engine/news.py`, called after the timeline): every preset now gets `news/` and `highlights/` in the existing formats (front matter, author Ryan Ramsaran, pictures in `news/images/`). Each story carries `moment: MOM-…` and the moment's `story` column names the file. Each story gets a scene picture and a chart of its measure (the moment marked, the target dashed). Scenario notes (the answer key) never appear in a story.
- **Portal**: every pack is built. The page carries the shared data; the chosen pack's data is fetched from `packs/<pack>/data.json` (pictures in `packs/<pack>/media/`). Choice: `?pack=` in the address, then the browser's last choice, then `one.config.json`.
- Picker under the ONE logo, above the search box; bigger brand (Big Shoulders Display). A strip on every page names the reality on show. Company → Company realities lists them; `#/scenario/<pack>` shows the timeline. KPI charts carry timeline markers that link to the stories. Site-only measures (injuries, PSE tiers, spills) now get a company line (the sum of sites).
- Still to do: the five guides (step 4).

## Session 10b: the five guides

- Guides written from each preset's actual results: sim/guides/<pack>.md (source), copied into packs/<pack>/guide.md at every run.
- Sections: In one line, The stages, What is happening to the business, Where ONE picks it up, Recommended actions (by OMS element), and Behind the scenario (the answer key).
- The site shows the guide on the reality's page (Company → Company realities → the reality on show). "Behind the scenario" is folded away under "Show what is really happening".
- Every link in the guides (KPIs, processes, stories) was checked against the built data: none broken.
- Near misses that really happen vs recorded, 2026 Jan–Oct: Steady 197/176, Drifting 205/150, Recovery 184/184, Cost-cutting 231/210, Growth 259/233.
