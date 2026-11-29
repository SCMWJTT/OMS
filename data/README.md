# data/

The numbers and highlights behind ONE's dashboards. The rules are in **`standards/data/ONE_Data_Standard.md`**.

| Folder or file | What it holds | How to update it |
|---|---|---|
| `kpi/kpis.csv` | One row per KPI: name, unit, owner, element, where the number comes from | Add a row for a new KPI |
| `kpi/targets.csv` | Targets per KPI per year, with who set them and why | Add rows each January |
| `kpi/history/<KPI-ID>.csv` | One file per KPI, one row per month (and site) | Add the new month at the bottom, then push |
| `highlights/*.md` | Achievements worth telling, one file each | Copy an existing file and change it |
| `highlights/images/` | Pictures for highlights | Drop the picture in and name it in the highlight |

News stories are in `company/news/`.

Edit the CSV files in Excel and save as **CSV UTF-8**. After a push, the site rebuilds itself and the build report says whether every file was read.
