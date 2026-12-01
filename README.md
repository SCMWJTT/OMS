# ONE — One Management System (ACE demonstration)

ONE publishes a company's controlled Word documents as a web portal arranged by OMS element, and draws its dashboards, process maps and news from plain data files. The demonstration company is **Acme Caribbean Energy (ACE)**, which is fictitious.

Live site: https://oms.cynmark.app

## The layers

The repository is partitioned so each layer can change without disturbing the others.

| Layer | What it is | Folders | Changes when |
|---|---|---|---|
| **1 Framework** | The fixed OMS: the rules for documents, data, icons, illustrations and processes, and the engine that checks documents | `protocol/`, `standards/` | ONE itself is revised |
| **2 Documents** | The company's controlled documents and process models drawn from them | `manuals/`, `finals/` (photos in `finals/images/`), `processes/` (models, maps, ledger tools), `drafts/`, `superseded/` | A document is issued or revised |
| **3 Company** | Who the company is: people, roles, functions, sites, org charts, profile, branding | `company/` | People join, leave or move |
| **4 Data** | What is happening: registers, KPIs, highlights, news. One folder per reality (**data pack**); `one.config.json` names the active one | `packs/<pack>/` | Every month, or a different pack is loaded |
| **5 Portal** | The website build and page code; the comments service | `portal/`, `worker/` | The site is improved |

Working notes and handovers are in `notes/`; examples in `samples/`.

A future **simulator** (layer 4 producer) will write new data packs in the same shape as `packs/ace-default/`.

## How the site is built

On every push to `main`, `.github/workflows/portal.yml` checks the documents against the ONE Protocol, reads layers 1 to 4 and publishes the portal. The build report lists the active pack and says whether every data file was read.
