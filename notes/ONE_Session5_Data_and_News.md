# ONE Session 5: data packs, news and document pictures

29 November 2026. Branch `data-standard-news`.

## What was done

| Item | Where |
|---|---|
| **ONE Data Standard v1.0**: KPIs, targets with their basis, highlights, watch items, news, pictures in documents; links to the Process Data Requirement as Part F | `standards/data/ONE_Data_Standard.md` |
| KPI register split: **one file per KPI** (60 KPIs, 12 new for the thin elements 1, 2, 3, 4, 5, 7, 8 and 10), definitions with `source` (how a real company gets it) and `headline`, targets with who set them, when and why | `data/kpi/` |
| Old KPI register files removed; the build rebuilds them in memory, so existing pages are unchanged | `registers/PRF-REG-001_*` (deleted) |
| News templates: Word (`.dotx`, story card table plus News Headline, Standfirst, Quote, Caption styles) and Markdown | `standards/templates/ONE_News_Template.*` |
| 10 sample stories (9 Markdown, 1 Word with an embedded picture) and 7 illustrations | `company/news/` |
| 6 sample highlights with 3 chart illustrations | `data/highlights/` |
| **Pictures in Word documents shown in the library**: taken from the Word file at every build (DrawingML and older VML pictures), shrunk, shown as collapsed figure bars with their caption; data tables of 3+ rows also collapse; "Open all figures and tables" button | `portal/build/build.js`, `portal/src/app.js`, `style.css` |
| Data pack reader and build check (prints one line per area and names any problem file) | `portal/build/packs.js` |
| Workflow: rebuilds on `data/**`; installs `sharp` to shrink pictures | `.github/workflows/portal.yml` |
| Tools used | `notes/ONE_Session5_Pack/tools/` (split_kpis.py, make_illustrations.py, make_news_word.js) |

The build found 28 pictures in 10 documents (Manual, AIM-STD-002, CON, EMR, ENG-901, ENG-410, OPS-STD-001, PPL-STD-003, WEL-STD-001, LDR-POL-001) that the library never showed before.

## Not yet built (next steps)

1. **News page** under Company plus the front-page strip of three stories, and automatic "today" cards from the KPI files.
2. **Wheel panel**: click an element, the wheel slides aside and opens tabs Pulse (headline KPIs with status colour), Wins (highlights), Watch (gaps, overdue actions, degraded controls, red KPIs).
3. Add the picture rules (Data Standard Part E, rules 1 to 4) to the ONE Document Standard at its next revision.
4. The two test pictures in ACE-LDR-POL-001 Rev 02 must be removed before the demo: one is a real government website screenshot, the other an unrelated photo contact sheet.
