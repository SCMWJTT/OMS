# standards/

ONE's own standards: how ONE content, visuals and data are made. Each standard has its own folder so it can grow without disturbing the others.

| Folder | Standard | Status |
|---|---|---|
| `templates/` | Word master template for controlled documents (`ONE_ACE_Master_Template_v5.dotx`); news story templates (`ONE_News_Template.dotx`, `ONE_News_Template.md`) | In use |
| `icons/` | **ONE Icon Standard** and the icon registry (`one-icons.json`) used by every diagram and chart | v1.0 |
| `process-data/` | **ONE Process Data Requirement**: the records ONE needs about a process to draw and measure it | v1.0 |
| `data/` | **ONE Data Standard**: KPIs (one file per KPI), targets with their basis, highlights, news, pictures in documents; optional [ODNA observation imports](data/ONE_ODNA_Observation_Standard.md) | v1.0 + pilot |
| `illustrations/` | **ONE Illustration Standard**: figure and table numbering, the ONE diagram theme (`one-diagram-theme.json`), the drawing kit and each document's diagram scripts; photograph placeholders, ODNA interactive operational atlas, illustration grammar and the image register in `finals/images/` | v1.2 |
| `operating-model/` | **ONE Operating Model (ODNA)**: typed ODNA vocabulary, source provenance, declared transfers and problem-led investigation | v0.3 pilot |
| `simulation/` | **ONE Simulation Model Specification**: how ONE simulates a company period (drivers, rules, parameters, scenarios, answer key) to produce data packs | v0.4 |

Room to extend, one folder each: `colour/` (if the colour rules outgrow the icon and illustration standards). Diagram and chart rules for documents now live in `illustrations/`; drawing rules for the portal's own process maps can join it or take their own folder.

The document publishing rules stay in `protocol/` (ONE Document Standard and its engine).
