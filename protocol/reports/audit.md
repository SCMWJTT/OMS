# ONE Auditor report

Protocol 1.0.0 · engine 1.0.0 · 2026-11-30

**43 files:** PASS 40 · PASS AFTER FIX 3

| Folder | File | Format | Legacy | Outcome | Errors (auto/manual) | Warnings |
|---|---|---|---|---|---|---|
| finals | ACE-AIM-PRA-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-AIM-STD-001 | STRICT | yes | PASS | 0 / 0 | 8 |
| finals | ACE-AIM-STD-002 | STRICT | yes | PASS | 0 / 0 | 10 |
| finals | ACE-BPM-PRA-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-BPM-PRA-002 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-BPM-PRA-003 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-CON-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-CON-STD-001 | STRICT | yes | PASS | 0 / 0 | 9 |
| finals | ACE-COW-PRC-001 | STRICT |  | PASS | 0 / 0 | 3 |
| finals | ACE-COW-PRC-002 | STRICT |  | PASS | 0 / 0 | 4 |
| finals | ACE-COW-STD-001 | STRICT | yes | PASS | 0 / 0 | 9 |
| finals | ACE-DOC-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-DOC-PRC-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-DOC-STD-001 | STRICT | yes | PASS | 0 / 0 | 8 |
| finals | ACE-DOC-STD-002 | STRICT | yes | PASS | 0 / 0 | 7 |
| finals | ACE-EMR-STD-001 | STRICT | yes | PASS | 0 / 0 | 9 |
| finals | ACE-ENG-SPC-410 | STRICT | yes | PASS AFTER FIX | 1 / 0 | 10 |
| finals | ACE-ENG-STD-901 | STRICT | yes | PASS | 0 / 0 | 7 |
| finals | ACE-ENV-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-FIN-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-HMA-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-INC-STD-001 | STRICT | yes | PASS | 0 / 0 | 9 |
| finals | ACE-LDR-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-LDR-POL-002 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-MNT-PRA-001 | STRICT |  | PASS | 0 / 0 | 1 |
| finals | ACE-MNT-STD-001 | STRICT | yes | PASS | 0 / 0 | 9 |
| finals | ACE-MOC-PRC-001 | STRICT | yes | PASS AFTER FIX | 1 / 0 | 8 |
| finals | ACE-OMS-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-OMS-STD-002 | STRICT | yes | PASS | 0 / 0 | 12 |
| finals | ACE-OPS-PRA-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-OPS-STD-001 | STRICT | yes | PASS | 0 / 0 | 9 |
| finals | ACE-PPL-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-PPL-STD-003 | STRICT | yes | PASS | 0 / 0 | 7 |
| finals | ACE-PRF-STD-002 | STRICT | yes | PASS | 0 / 0 | 8 |
| finals | ACE-PSM-STD-001 | STRICT | yes | PASS | 0 / 0 | 8 |
| finals | ACE-RSK-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-RSK-PRA-001 | STRICT |  | PASS | 0 / 0 | 1 |
| finals | ACE-RSK-STD-001 | STRICT | yes | PASS | 0 / 0 | 7 |
| finals | ACE-SEC-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-STK-POL-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-WEL-PRA-001 | STRICT |  | PASS | 0 / 0 | 0 |
| finals | ACE-WEL-STD-001 | STRICT | yes | PASS | 0 / 0 | 9 |
| manuals | ACE-OMS-MAN-001 | STRICT |  | PASS AFTER FIX | 1 / 0 | 15 |

## Findings

### finals/ACE-AIM-STD-001_Asset_Integrity_Management_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G3** warning: Primary function 'Engineering & Projects / Asset Integrity and Inspection' is not one of the 13 ACE functions
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Standard (Level 2)', should be 'ACE-AIM-STD-001'
- **G8** warning: Reviewer: Marc Gomes left ACE on 2026-08-31; name the current Maintenance & Integrity Manager at the next revision
- **G9** warning: RiskControl paragraph without a Control ID — _A green maintenance schedule is not proof of barrier health _
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-AIM-STD-002_Inspection_Management_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G3** warning: Primary function 'Asset Integrity and Inspection (AIM)' is not one of the 13 ACE functions
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ACE-AIM-STD-002 | ONE management system', should be 'ACE-AIM-STD-002'
- **G8** warning: Reviewer: Marc Gomes left ACE on 2026-08-31; name the current Maintenance & Integrity Manager at the next revision
- **G8** warning: ProcessOwner: Marc Gomes left ACE on 2026-08-31; name the current Maintenance & Integrity Manager at the next revision
- **G9** warning: RiskControl paragraph without a Control ID — _Equipment with unknown remaining integrity, missing critical_
- **G9** warning: RiskControl paragraph without a Control ID — _Access and exposure risks for radiography, confined space, w_
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-CON-STD-001_Contractor_and_Supplier_Management_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ACE-CON-STD-001 — Contractor and Supplier Management Standard', should be 'ACE-CON-STD-001'
- **G9** warning: RiskControl paragraph without a Control ID — _Where the scope could affect a major accident barrier, safet_
- **G9** warning: RiskControl paragraph without a Control ID — _High-risk contractors shall demonstrate that worksite superv_
- **G9** warning: RiskControl paragraph without a Control ID — _Work involving an ineffective or unavailable critical barrie_
- **G9** warning: RiskControl paragraph without a Control ID — _Nonconforming safety-critical items shall remain segregated _
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-COW-PRC-001_Permit_to_Work_Procedure_Rev01.docx — PASS
- **G6** warning: 1 section(s) carry more than 3 tags
- **G8** warning: Author: Adrian Rodriguez is now Offshore Production Supervisor; name the current Permit to Work Coordinator (Offshore) at the next revision
- **G8** warning: Custodian: Adrian Rodriguez is now Offshore Production Supervisor; name the current Permit to Work Coordinator (Offshore) at the next revision

### finals/ACE-COW-PRC-002_Isolation_and_Reinstatement_Procedure_Rev01.docx — PASS
- **G6** warning: 1 section(s) carry more than 3 tags
- **G8** warning: Reviewer: Adrian Rodriguez is now Offshore Production Supervisor; name the current Permit to Work Coordinator (Offshore) at the next revision
- **G8** warning: Approver: Marc Gomes left ACE on 2026-08-31; name the current Maintenance & Integrity Manager at the next revision
- **G8** warning: DocumentOwner: Marc Gomes left ACE on 2026-08-31; name the current Maintenance & Integrity Manager at the next revision

### finals/ACE-COW-STD-001_Control_of_Work_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G3** warning: Primary function 'Operations — Control of Work' is not one of the 13 ACE functions
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Standard (Level 2)', should be 'ACE-COW-STD-001'
- **G8** warning: Author: Adrian Rodriguez is now Offshore Production Supervisor; name the current Permit to Work Coordinator (Offshore) at the next revision
- **G8** warning: ProcessOwner: Adrian Rodriguez is now Offshore Production Supervisor; name the current Permit to Work Coordinator (Offshore) at the next revision
- **G8** warning: Custodian: Adrian Rodriguez is now Offshore Production Supervisor; name the current Permit to Work Coordinator (Offshore) at the next revision
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-DOC-STD-001_Document_Records_Management_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Standard (Level 2)', should be 'ACE-DOC-STD-001'
- **G9** warning: RiskControl paragraph without a Control ID — _A site team shall not rely on an unapproved draft to justify_
- **G9** warning: RiskControl paragraph without a Control ID — _Where a cyber incident, broken link or repository outage mak_
- **G9** warning: RiskControl paragraph without a Control ID — _If a current instruction cannot be shown to be approved and _
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-DOC-STD-002_Operational_Document_Publishing_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Standard (Level 2)', should be 'ACE-DOC-STD-002'
- **G9** warning: RiskControl paragraph without a Control ID — _Work involving a safety-critical element shall identify the _
- **G9** warning: RiskControl paragraph without a Control ID — _Where the publication view is unavailable or out of synchron_
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-EMR-STD-001_Emergency_Crisis_and_Business_Continuity_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ACE-EMR-STD-001 — Emergency, Crisis and Business Continuity Standard', should be 'ACE-EMR-STD-001'
- **G9** warning: RiskControl paragraph without a Control ID — _Protection of life, safe isolation and prevention of escalat_
- **G9** warning: RiskControl paragraph without a Control ID — _Where a critical response resource is impaired, the Area Aut_
- **G9** warning: RiskControl paragraph without a Control ID — _Personnel shall not disclose personal casualty details, spec_
- **G9** warning: RiskControl paragraph without a Control ID — _Recovery actions that change plant, controls, competence or _
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-ENG-SPC-410_Safety_Instrumented_Systems_Specification_Rev01.docx — PASS AFTER FIX
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G3** error (auto-fix): ODS.Level 'Technical' is not a number 1–5
- **G4** warning (auto-fix): Control table values not in Meta controls: DocumentType, IssueDate, Author, Reviewer, Endorser, Approver, DocumentOwner, Custodian, PrimaryFunction, Framework, TitleOMSTags, Classification, Applicability, ReviewInterval
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ACE-ENG-SPC-410 • Specification • 6.2, 6.4, 5.1', should be 'ACE-ENG-SPC-410'
- **G9** warning: RiskControl paragraph without a Control ID — _A generic example of a shutdown loop must never substitute f_
- **G9** warning: RiskControl paragraph without a Control ID — _A control loop, alarm or operator response shall not be cred_
- **G9** warning: RiskControl paragraph without a Control ID — _A single shared component or service that can defeat both th_
- **G9** warning: RiskControl paragraph without a Control ID — _No test is complete until temporary bypasses, forced values,_
- **G9** warning: RiskControl paragraph without a Control ID — _Do not bypass or suppress a credited safety function solely _
- **G10** warning: ODS.Parent not set

### finals/ACE-ENG-STD-901_Engineering_Standards_Framework_and_Technical_Authority_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table values not in Meta controls: DocumentType, IssueDate, Author, Reviewer, Endorser, Approver, DocumentOwner, Custodian, PrimaryFunction, Framework, TitleOMSTags, Classification, Applicability, ReviewInterval
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ACE-ENG-STD-901 • Standard • 6.2, 3.1, 2.6', should be 'ACE-ENG-STD-901'
- **G9** warning: RiskControl paragraph without a Control ID — _A deviation affecting a major accident barrier shall not be _
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-INC-STD-001_Incident_Reporting_and_Investigation_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G3** warning: Primary function 'HSE & Compliance / Incidents and Learning' is not one of the 13 ACE functions
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Standard (Level 2)', should be 'ACE-INC-STD-001'
- **G9** warning: RiskControl paragraph without a Control ID — _Incident investigations shall not compromise emergency respo_
- **G9** warning: RiskControl paragraph without a Control ID — _Barrier-related investigation recommendations shall identify_
- **G9** warning: RiskControl paragraph without a Control ID — _The worked example demonstrates classification and evidence _
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-MNT-PRA-001_Equipment_Criticality_and_SCE_Maintenance_Practice_Rev01.docx — PASS
- **G8** warning: Reviewer: Marc Gomes left ACE on 2026-08-31; name the current Maintenance & Integrity Manager at the next revision

### finals/ACE-MNT-STD-001_Maintenance_Management_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G3** warning: Primary function 'Operations — Maintenance & Integrity' is not one of the 13 ACE functions
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Standard (Level 2)', should be 'ACE-MNT-STD-001'
- **G8** warning (auto-fix): Endorser: role qualifier after the title in 'Sharon Alexander — Rotating Equipment Lead (Technical Authority)'
- **G8** warning: ProcessOwner: Marc Gomes left ACE on 2026-08-31; name the current Maintenance & Integrity Manager at the next revision
- **G8** warning: Custodian: Marc Gomes left ACE on 2026-08-31; name the current Maintenance & Integrity Manager at the next revision
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-MOC-PRC-001_Management_of_Change_Procedure_Rev01.docx — PASS AFTER FIX
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G3** warning: Primary function 'Engineering & Projects / Technical Excellence' is not one of the 13 ACE functions
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Procedure (Level 3)', should be 'ACE-MOC-PRC-001'
- **G8** error (auto-fix): Reviewer: 'Arjun Gittens — Offshore Operations Manager' — register title is 'Offshore Operations Manager (Gulf of Paria)'
- **G8** warning (auto-fix): Endorser: role qualifier after the title in 'Michelle de Verteuil — Process Engineering Lead (Technical Authority)'
- **G9** warning: RiskControl paragraph without a Control ID — _An intended protective function is not a credited barrier un_
- **G9** warning: RiskControl paragraph without a Control ID — _Where work affects an active barrier, the job is held until _
- **G10** warning: ODS.Parent not set

### finals/ACE-OMS-STD-002_Deviation_and_Exemption_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table values not in Meta controls: TitleOMSTags
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE | Standard (Level 2) | ACE-OMS-STD-002', should be 'ACE-OMS-STD-002'
- **G9** warning: RiskControl paragraph without a Control ID — _Consider common-cause failures, dependent barriers, the leng_
- **G9** warning: RiskControl paragraph without a Control ID — _Do not count a manual watch, additional inspection or proced_
- **G9** warning: RiskControl paragraph without a Control ID — _For emergency shutdown, fire and gas, pressure protection or_
- **G9** warning: RiskControl paragraph without a Control ID — _Where an impaired barrier changes the risk during the approv_
- **G9** warning: RiskControl paragraph without a Control ID — _Failure to demonstrate an acceptable independent barrier res_
- **G9** warning: RiskControl paragraph without a Control ID — _Vendor assurance and a purchase order do not authorize an en_
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-OPS-STD-001_Operating_Envelopes_and_Operating_Limits_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G3** warning: Primary function 'Operations (OPS)' is not one of the 13 ACE functions
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ACE-OPS-STD-001 | ONE management system', should be 'ACE-OPS-STD-001'
- **G9** warning: RiskControl paragraph without a Control ID — _When a limit is uncertain, inaccessible or contradicted by a_
- **G9** warning: RiskControl paragraph without a Control ID — _For operating modes outside the verified design case, the Ar_
- **G9** warning: RiskControl paragraph without a Control ID — _The Shift Supervisor shall secure the plant when the approve_
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-PPL-STD-003_Competence_Assurance_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ACE-PPL-STD-003 — Standard (Level 2)', should be 'ACE-PPL-STD-003'
- **G9** warning: RiskControl paragraph without a Control ID — _Task criticality shall be established using the ACE Risk Mat_
- **G9** warning: RiskControl paragraph without a Control ID — _A contractor competence deficiency affecting a major-acciden_
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-PRF-STD-002_Assurance_and_Audit_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G3** warning: Primary function 'HSE & Compliance / Internal Audit & Risk Assurance' is not one of the 13 ACE functions
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Standard (Level 2)', should be 'ACE-PRF-STD-002'
- **G8** warning (auto-fix): Approver: role qualifier after the title in 'George Habib — VP HSE & Compliance (system owner)'
- **G8** warning (auto-fix): Approver: role qualifier after the title in 'Nicole Lange — Head of Internal Audit & Risk Assurance (audit authority)'
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-PSM-STD-001_Process_Safety_and_Hazard_Study_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Standard (Level 2)', should be 'ACE-PSM-STD-001'
- **G8** warning (auto-fix): Endorser: role qualifier after the title in 'Damian Daniel — Process Safety Lead (Technical Authority)'
- **G9** warning: RiskControl paragraph without a Control ID — _A credited barrier that is unavailable, inhibited, overdue f_
- **G9** warning: RiskControl paragraph without a Control ID — _Never count the same physical function twice under different_
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-RSK-PRA-001_Controls_and_Barrier_Linkage_Practice_Rev01.docx — PASS
- **G8** warning: Reviewer: Marc Gomes left ACE on 2026-08-31; name the current Maintenance & Integrity Manager at the next revision

### finals/ACE-RSK-STD-001_Risk_Management_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ONE / ACE controlled document — Standard (Level 2)', should be 'ACE-RSK-STD-001'
- **G9** warning: RiskControl paragraph without a Control ID — _When a safety-critical element is bypassed, failed or overdu_
- **G9** warning: RiskControl paragraph without a Control ID — _An administrative restriction cannot be assumed to fully rep_
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### finals/ACE-WEL-STD-001_Well_Integrity_Management_Standard_Rev01.docx — PASS
- **G3** warning (auto-fix): Property ODS.Parent missing (added in template v5)
- **G4** warning (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister, Parent
- **G4** warning (auto-fix): Word built-in subject is 'ACE-WEL-STD-001 — Standard (Level 2)', should be 'ACE-WEL-STD-001'
- **G9** warning: RiskControl paragraph without a Control ID — _A degraded barrier shall not be treated as available solely _
- **G9** warning: RiskControl paragraph without a Control ID — _Personnel shall not bleed or pressure-cycle an anomalous ann_
- **G9** warning: RiskControl paragraph without a Control ID — _A well classified W3 shall be prevented from normal producti_
- **G9** warning: RiskControl paragraph without a Control ID — _A suspended well shall retain a documented barrier and monit_
- **G10** warning: ODS.Parent not set
- **G13** warning: No implementing processes and procedures table

### manuals/ACE-OMS-MAN-001_OMS_Manual_Rev04.docx — PASS AFTER FIX
- **G4** error (auto-fix): Control table lacks v5 rows: Level, ProcessOwner, RoleRegister
- **G6** warning: Heading has no tag line — _How to use this Manual_
- **G6** warning: Heading has no tag line — _Reading the Manual_
- **G6** warning: Heading has no tag line — _Contents_
- **G6** warning: Heading has no tag line — _Element 1 — Commitment and accountability_
- **G6** warning: Heading has no tag line — _Element 2 — Policies, standards and objectives_
- **G6** warning: Heading has no tag line — _Element 3 — Organisation, resources and capability_
- **G6** warning: Heading has no tag line — _Element 4 — Stakeholders and customers_
- **G6** warning: Heading has no tag line — _Element 5 — Risk assessment and control_
- **G6** warning: Heading has no tag line — _Element 6 — Asset design and integrity_
- **G6** warning: Heading has no tag line — _Element 7 — Plans and procedures_
- **G6** warning: Heading has no tag line — _Element 8 — Execution of activities_
- **G6** warning: Heading has no tag line — _Element 9 — Monitoring, reporting and learning_
- **G6** warning: Heading has no tag line — _Element 10 — Assurance, review and improvement_
- **G6** warning: Heading has no tag line — _Appendices_
- **G6** warning: Heading has no tag line — _Appendix 4 — Glossary_