# NYC’s hidden rat hotspots

**Chinonso Michael-Uzor · Python and Tableau · 2022–2025**

*BAIT 518 — Data Visualization | UBC Sauder MBAN | Fall 2026*

Where might a complaint-driven inspection strategy miss rat activity? Across 59 NYC community districts, **12 districts** had relatively few complaints per resident but a high share of initial inspections with evidence of rats. The analysis compares 153,414 complaints with 607,363 initial inspections, including 132,052 positive findings.

[Explore the notebook](analysis.ipynb) · [Download the Tableau workbook](NYC_Rat_Inspection_Analytics.twbx) · [Browse the district data](tableau_export/district_analysis.csv)

## What changes when coverage matters?

I ranked districts outside mapped mitigation zones using 2022–2024 data, then compared 2025 inspection outcomes in each model’s ten highest-ranked districts.

| Model | Detection / complaints / coverage gap weights | 2025 inspections | Positive | Detection rate |
|---|---|---:|---:|---:|
| Original | 50% / 50% / 0% | 19,281 | 5,326 | 27.6% |
| Detection-led | 70% / 30% / 0% | 11,007 | 3,854 | 35.0% |
| Coverage-aware | 50% / 20% / 30% | 6,851 | 2,621 | 38.3% |

The coverage-aware group had **1.82 times** the detection rate across eligible districts. The original group recorded more total findings across nearly three times as many inspections. These groups overlap and inspectors selected properties nonrandomly. The comparison helps identify districts for review but cannot predict the effect of shifting inspection resources.

## Explore the dashboards

![Hidden Hotspots](assets/dashboard-01-hidden-hotspots.png)

![Patterns and Persistence](assets/dashboard-02-patterns-and-persistence.png)

![Inspection Priorities](assets/dashboard-03-inspection-priorities.png)

Download the packaged workbook and open it in Tableau Desktop. Use the Window menu to select a dashboard.

1. **Hidden Hotspots** — Select a district on the map or scatterplot to compare complaint rates, inspection findings and borough coverage.
2. **Patterns and Persistence** — Compare seasonal reporting with detection. Complaints peaked in July, while the share of positive inspections peaked in January.
3. **Inspection Priorities** — Compare the 2025 test results with a separate priority list calculated using all four years.

## Data and reproducibility

The analysis uses NYC Open Data 311 complaints, initial rodent inspections, mitigation-zone summaries and 2020 Census population counts. Districts approximate mitigation boundaries. Detection describes inspected properties and cannot measure citywide prevalence directly.

### Reproduce the results

Download and extract the repository or clone it. From its root, use **Python 3.12**. All eight [analysis inputs and their definitions](data/README.md) are included. Only package installation needs internet access. Tableau is optional.

**macOS or Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe reproduce.py
```

The [runner](reproduce.py) executes the notebook in a new kernel and checks four charts, ten CSV tables, the district map, all 13 embedded Tableau data files and the workbook sheet counts. A mismatch raises an error. The workbook layout still requires a visual check in Tableau.

| Generated path | Purpose |
|---|---|
| `build/analysis.ipynb` | Executed notebook with tables and charts |
| `build/tableau_export/` | Recalculated results checked against the [reference exports](tableau_export/) |
| `build/series/` | Chart inputs for worksheets 08–17, rebuilt by the [Tableau verification script](scripts/tableau.py) |

To explore interactively, activate the environment, install JupyterLab with `python -m pip install jupyterlab`, and run `python -m jupyter lab analysis.ipynb`. Select the environment’s Python kernel. The notebook writes only to the build folder. The runner also performs the workbook checks.

The reproducible workflow starts with grouped counts. Raw municipal records and individual property identifiers are excluded. The [data notes](data/README.md) document source limitations, the ranking tie rule and optional preparation from cleaned files. The packaged workbook is a snapshot and remains unchanged on rerun.

This independent analysis builds on a collaborative graduate project. The notebook documents the validation, sensitivity checks and scoring methodology.

Originally completed as a team project for BAIT 518 — Data Visualization at UBC Sauder. This portfolio version extends the original work through additional analytical validation, AI-assisted reconstruction and interactive dashboard development.


