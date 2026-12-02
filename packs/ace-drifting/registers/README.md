# registers/ (in the ace-default pack)
Data spine registers (CSV): BPM-REG-001 Process Register, RSK-REG-001 Risk Register, RSK-REG-002 Controls Register, AIM-REG-001 SCE Register, AIM-REG-002 Assets, INC-REG-001 Events and Actions, OMS-REG-001 Objectives and Opportunities, DOC-REG-001 Document Register, MOC-REG-001 MOC Register, the process ledgers (BPM-LOG-*), capacity (BPM-CAP-001), scenario log (BPM-SCN-001), value assumptions (BPM-VAL-001) and the CI register (CI-REG-001).

The register file names used in `protocol/one-protocol.json` (for example `registers/RSK-REG-001.csv`) are read **inside the active pack**, so they stay the same in every pack.

The KPIs (PRF-REG-001) are in this pack's `kpi/` folder: one file per KPI, plus `kpis.csv` and `targets.csv`. See `standards/data/ONE_Data_Standard.md`. The Excel workbook that used to sit here, a snapshot from before the KPI split, is now in `superseded/`.

Some of these registers hold fixed company facts (the list of assets, risks and controls) next to things that change (ratings, health, events). For now the whole folder belongs to the pack. Splitting the fixed lists into the company layer comes when the simulator needs it.
