# The ONE simulator: what exists, what it is worth, what comes next

Written 2 December 2026, when the simulator was parked so that work could return to the documentation layer, process mapping, KPIs and CI.
Engine version 0.3.0. It covers the work merged up to PR #25, plus the training file `sim/training/ONE_Training_Drifting.html`.

---

## 1. Why it is parked, in one paragraph

ONE's value lies in the documentation layer and in what attaches directly to it: processes, KPIs, controls, risks and CI. The simulator does not create that value. It *demonstrates* it, *tests* it and *trains people on* it. Real clients will see a simulated company as closed and artificial, and their real problem is getting data out of their own systems, which the simulator skips. So the simulator stays as a demo and test tool. It is not the product, and nothing more is built on it until the layers it serves are stronger.

---

## 2. What exists

### The engine (`sim/`)

- **A month-by-month model of ACE**, January 2024 to October 2026, built from cause and effect. Business pressure flows into people, then maintenance and asset condition, then control health, then events, production, finance and assurance. It uses Python's standard library only.
- **Every number the model uses is in one table** (`params/ace-baseline.csv`, about 230 rows). Each row has a unit, a basis and a source or "Assumption". A separate file sets oil price, gas price and TT$ per US$ by month.
- **All 20 mapped processes are simulated case by case** through their own steps. Steps queue for the hours people have each week (`BPM-CAP-001`), which produces the process ledgers behind the process pages.
- **Scenarios are small JSON files.** Each one changes parameters from a date ("hold spend flat from January 2025"), plants events ("PL-101 leaks on 22 June 2026") and adds timeline moments. A scenario with the same seed reproduces the same pack, byte for byte.
- **A calibration check** (`check.py`) compares each pack with the hand-built reference on 25 measures plus a process table. Steady passes 25/25.

### The five presets (`packs/`)

| Preset | Story | Calibration |
|---|---|---|
| Steady (site default) | ACE as it is, with ordinary problems | 25/25 core, 19/20 processes |
| Drifting into failure | Quiet cuts and slipping habits; PL-101 fails as a Tier 1 in June 2026 | 24/25, 17/20 |
| Recovery after an incident | K-2301 fire, then a safety reset that finds PL-101 early | 25/25, 17/20 |
| Cost-cutting year | Oil at US$62, a 22% budget cut; the leak comes two months early | 24/25, 16/20 |
| Growth | Six new wells with the same staff; permits and contractors overwhelmed | 25/25, 13/20 |

The stressed presets are *meant* to miss some calibration checks.

### What each preset contains

- The same registers, KPI files and process ledgers as a real pack, so the site cannot tell the difference.
- **A timeline** (`timeline/moments.csv`, ONE Data Standard Part G) with briefs.
- **News and highlights** in the house format, with a picture and a chart for each story, each tied to its moment.
- **A guide** (`guide.md`): the stages, what happens to the business, where ONE picks it up, and recommended actions.
- **An answer key** (`truth/`, not shown on the site):
  - every planted change, and what it should cause
  - the hidden true state, month by month
  - the true figures before under-reporting (for example, true near misses against recorded ones)

### On the site

- A picker under the logo and a page for each reality under Company → Company realities, holding its guide and timeline.
- Timeline markers on the KPI charts.
- A **Run simulation** button in GitHub Actions.

### Training

`sim/training/ONE_Training_Drifting.html`: six roles walk through the site in the Drifting reality, and the walkthrough lists 12 gaps it found.

---

## 3. Your feedback, with my view

I agree with nearly all of it. A few additions:

- **"It's circular."** True, and it can be partly broken without a real client. Let someone who has never seen ONE's internals write a scenario file: plant three problems and keep them secret. Then have someone else use the site to find them. Scenario files are short enough for a non-programmer to write. This is the honest version of the test, and it is cheap.
- **"Hindsight: the chain is designed to be findable."** Also true. The model has noise knobs (reporting share, event rates, random seeds) that could hide signals, but nobody has tested how much noise breaks detection. That is the useful question: *at what noise level does ONE stop catching it?*
- **"The gaps match what paid tools sell."** Agreed. That's also why analytics are not where ONE should compete. Every competitor can draw a KPI chart. What none of them do well is tie the chart to the *binding sentence in the document* that requires the thing being measured. Your shall-level coverage idea (section 6) is the real differentiator, and it belongs to the documentation layer, not the simulator.
- **"No money argument yet."** It is closer than it looks; see section 4.

---

## 4. The money argument: a first figure from what exists

The model already costs events: a Tier 1 release at US$2 million plus US$20,000 per barrel spilled, lost time injuries, SCE failures and so on. These are labelled assumptions in the parameter table. Production and operating cost are monthly KPIs, and oil price is in the market schedule.

All five presets are identical to the end of 2024. Comparing each with Steady over January 2025 to October 2026:

| Preset | Spend vs Steady | Oil sales vs Steady | Net |
|---|---|---|---|
| **Drifting** | about US$1.8M less (savings of about US$4.7M, minus about US$2.9M direct leak cost) | **US$11.7M less** (121,000 bbl lost) | **about US$10M worse off** |
| Recovery | about US$2.4M more (the reset) | US$7.5M more (PL-101 never shuts in) | about US$5M better off |
| Cost-cutting | about US$20.7M less | US$1.9M less | about US$19M better off *in this window* |
| Growth | about US$9M more | US$31.4M more | about US$22M better off |

Oil sales are gross, before royalties and tax. Gas is left out. Fines, reputation and a regulator's restrictions are not modelled.

What this says:

- **Drifting is the clean story.** The cuts saved about US$5 million, and the failure they led to cost about US$15 million. Recovery shows the reverse: spend more and earn more.
- **Cost-cutting is the honest warning.** On these numbers the cut "pays", because the risk it creates (an earlier leak, higher true near misses) is not priced. A real client would see the same thing in their own accounts. ONE's job is to put the unpriced risk beside the saving. The number to add is a risk cost: the probability of a major event times its cost, carried on the risk register. That's a small step from what R-PAP-01 already holds.

**Recommendation:** keep one sentence on top of everything: *"In the Drifting reality, the warning signs were on ONE about 14 weeks before the leak, and acting on them would have protected about US$15 million."* It joins the miss-time number to the money number. The 14 weeks runs from the first excursion on 9 March to the leak on 22 June.

---

## 5. What a real client would actually value

The simulated company is of no interest to a client. These are what they *would* pay attention to, roughly in order:

1. **A specification of the data they must extract.** The simulator's outputs follow the ONE Data Standard, file by file and column by column. So the packs are a worked example of "this is what clean data looks like", and of what to ask each system for. This reframes the hard part you named: the simulator doesn't solve extraction, but it defines the target, and that is where a data project starts.
2. **A test bed for their extraction.** When a client's permit or maintenance extract is mapped into the ONE format, it can be checked against a simulated pack of the same shape: same columns, same ranges, same process steps. Synthetic data is how you test a pipeline before real data flows.
3. **A safe demo on a company like theirs.** Showing a manager *their* OMS documents on top of a believable company is more convincing than an empty system. It is only credible if the parameters are visibly sourced and the answer key is shown.
4. **Training.** The training file shows that the realities make good exercises: here is a year at a company, where would you have acted? Clients' supervisors could do this without risk to real data.
5. **"What if" on their own baseline (later, and only with real data).** Once a client's processes and lanes are calibrated, the same engine can answer questions like "what happens to permit waits if we cut contractor hours by 15%?". This is real value, but it depends on real data first.
6. **Proof the system works.** The answer-key detection score (planted problems found, and how early) is a product test ONE can run on every release. Clients won't run it, but they will want to know it exists.

What a client will **not** value: more presets, more storylines or more realism in the simulated company for its own sake. Build none of that until a client asks.

---

## 6. Your process mapping notes: where each one belongs

Most of your process mapping points strengthen the documentation layer, which is where the work is going next. They are recorded here so they aren't lost.

| Idea | Layer | Needs the simulator? |
|---|---|---|
| Link at the "shall" level: each binding sentence tied to a step, a control and a measure, giving a coverage score ("42 binding requirements, 31 on a step, 19 measured, 4 with no owner") | Documents + processes | No. **This is the strongest next step for ONE.** |
| Show where each step's target time came from ("from clause X" or "assumed") | Processes | No |
| Flag the steps with no controls (45 of 166) | Processes | No |
| Documented vs observed: "the standard says A, B, C; 71% of cases did that; here is where the rest went" | Processes | Uses ledgers, real or simulated |
| A one-sentence "what this process is for and where it is struggling" at the top of each process page | Portal | No |
| Data confidence on the page: which numbers are from systems, which are simulated or assumed | Portal | No |
| Events as markers on the process step they affected | Portal | Uses events, real or simulated |
| Side-by-side of two realities on one process page | Portal | Yes (or this year against last year, with real data) |

From the training file's 12 gaps, six need no simulator work:

- a "what's getting worse" panel
- "read with" links between KPIs
- events flagging their risk for re-rating
- a chain view per risk
- targets for measures that have none
- follow-up news

These apply equally to real data.

---

## 7. The parked backlog (if and when the simulator comes back)

In order of value:

1. **The answer-key detection score.** For each planted problem: the first month ONE showed a sign, the month a manager would have to notice, and the miss time. One table per pack, and the headline number for section 4.
2. **The blind test.** An outsider writes a scenario, and a second person hunts for it on the site.
3. **Risk cost** on the risk register (probability × consequence in money), so cost-cutting shows its hidden price.
4. **Noise test.** Raise noise until detection fails, and report where that point is.
5. **Control health from events**, inside the simulator: a deferral with no expiry fails C-AIM-004 the day it is entered, and an excursion degrades the inhibitor controls.
6. **Training and competence by role.**
7. **An audit-depth measure.**
8. **Mapping-session fixes:** temporary wait-scale rows for the Permit to Work (COW), Logistics (LOG) and Well Handover (WEL-001) processes, and their waits against due dates.
9. **Real-data mode:** run the engine forward from a client's actual history instead of from ACE's.

---

## 8. How to pick it up again

- **Read first:**
  - `sim/README.md`
  - the Simulation Model Specification (`standards/simulation/`)
  - Data Standard Part G (`standards/data/`)
  - the session notes in `notes/ONE_Session9_Presets_and_Timeline.md`
- **Run:** GitHub → Actions → Run simulation, or `python3 sim/run.py --scenario sim/scenarios/<name>.json` then `python3 sim/check.py <pack>`.
- **Guides** are written by hand in `sim/guides/` from each pack's results. A re-run copies them into the pack, but if a scenario changes, its guide must be rewritten.
- **Nothing on the site depends on the simulator.** A real client's pack in the same format replaces a simulated one, and the presets can be removed without breaking anything.
