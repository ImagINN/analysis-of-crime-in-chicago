# Analysis of Crime in Chicago

This project examines how monthly reported crime counts in Chicago changed before the COVID-19 pandemic (2017–2019), during it (2020–2021) and after it (2022–2024). It uses the City of Chicago's open "Crimes – 2001 to Present" dataset and looks at which crime types and police districts are associated with the largest changes, using time-series methods in Python.

![Monthly reported incidents, 2017–2024](exports/figures/fig01_monthly_incidents.png)

## Research question

How did the number of reported crimes in Chicago change before, during and after COVID-19, and which crime types and police districts are associated with these changes?

The study is **descriptive**. No predictive model is trained; the goal is to measure and interpret changes in counts and in the crime mix. Results are described as associations, not causes.

## Data

| | |
|---|---|
| Source | City of Chicago Data Portal, [Crimes – 2001 to Present](https://data.cityofchicago.org/Public-Safety/Crimes-2001-to-Present/ijzp-q8t2) (`ijzp-q8t2`) |
| Accessed | 15 December 2026, through the public Socrata API (no key needed) |
| Scope | incidents dated January 2017 – December 2024, 1,987,879 records |
| Unit | one reported incident (homicides: one record per victim) |
| Target | number of reported incidents per calendar month (a **count**, not a rate) |
| Grain | calendar month, 96 months |
| Periods | pre-COVID 2017–19 (36 months), COVID 2020–21 (24), post-COVID 2022–24 (36) |

The data contains no names or personal identifiers: addresses are at block level and coordinates are shifted by the publisher. Only aggregated counts are used. The raw data is not stored in this repository (about 476 MB); the download script fetches it. The portal is updated daily, so a later download can give slightly different counts.

## How to run

Requirements: Python 3.11+ and the packages below (the versions used are in brackets).

```bash
pip install pandas numpy matplotlib statsmodels scipy pyarrow jupyter
```

pandas 2.3, numpy 2.3, matplotlib 3.10, statsmodels 0.14, scipy 1.18, pyarrow 21 and Python 3.13 were used.

1. **Download the data** (run from the repository root; years already present are skipped):

   ```bash
   python scripts/download_data.py
   ```

   This writes `data/raw/crimes_2017.csv` … `crimes_2024.csv`.

2. **Run the notebooks in order** from the `notebooks/` folder (Jupyter *Run All*, or for example):

   ```bash
   cd notebooks
   jupyter nbconvert --to notebook --execute --inplace 0*.ipynb
   ```

   Notebook 03 writes the cleaned data to `data/processed/`, which notebooks 04 and 05 read. All figures go to `exports/figures/` and all tables to `exports/tables/`. All paths are relative.

3. **Build the report PDF (optional).** Needs [pandoc](https://pandoc.org) and Google Chrome or Chromium:

   ```bash
   python scripts/build_report.py
   ```

   Set the `CHROME` environment variable if Chrome is not in its default macOS location. The output `docs/report/report.pdf` is not tracked by git.

## Repository structure

```
├── scripts/
│   ├── download_data.py        download 2017–2024 records from the portal API
│   └── build_report.py         Markdown -> HTML (pandoc) -> PDF (headless Chrome)
├── src/
│   ├── label_maps.py           label harmonisation maps (districts, crime types, locations)
│   └── plot_style.py           shared chart style and colour palette
├── notebooks/
│   ├── 01_data_overview.ipynb              columns, types, missing values, first charts
│   ├── 02_data_quality_checks.ipynb        repeated case numbers, district codes, label variants
│   ├── 03_data_preparation.ipynb           cleaning, analysis fields, monthly series
│   ├── 04_time_series_and_anomaly.ipynb    trend, seasonality, smoothing, YoY/MoM, anomalies
│   └── 05_driver_analysis.ipynb            crime groups, districts, arrest/domestic share, locations
├── exports/
│   ├── figures/                35 PNG charts
│   └── tables/                 10 CSV tables
├── docs/
│   ├── report/                 report source (Markdown + CSS)
│   └── report_notes.md         cleaning decisions and key findings
└── data/                       raw and processed data (created locally, not tracked)
```

## Methods

- **Time-series profile:** monthly counts with period means, a seasonal profile by period and an STL decomposition (`period=12`, robust) into trend, seasonal and remainder parts.
- **Smoothing and comparison:** 3-month centred and 12-month trailing rolling means; year-over-year (YoY) and month-over-month (MoM) percentage change; period means compared with per-day counts as a check.
- **Anomaly rule:** the expected value of a month is the mean of the same calendar month in 2017–2019. The score is z = (observed − expected) / SD of the 2017–2019 deviations, and a month is anomalous when |z| > 3. Anomalous months are broken down by crime group.
- **Driver (segment) analysis:** for each crime group and police district, the change in mean monthly incidents between two periods. Because the segments partition the total, these contributions add up to the total change. Decomposition paths go from the total to crime groups to districts. The fall in the arrest share is split into a crime-mix effect and a within-group effect.
- **Robustness:** anomaly thresholds 2 and 2.5, an STL-remainder rule, different rolling windows, and single-year comparisons for the driver ranking (Spearman correlation).

## Key decisions

- **No predictive model.** The aim is to describe and interpret change, so the analysis stays descriptive.
- **Categorical explanatory variables only:** crime type, district, arrest, domestic and location. No weather or other external numeric data.
- **Monthly grain.** It matches the business question and removes a daily artefact: incidents with an estimated date pile up on the 1st of the month (about 846 per day against 675 on other days).
- **Repeated case numbers kept.** 476 records share 221 case numbers; all are homicides with several victims, which the portal records once per victim.
- **District codes.** `16` was recoded to `016`. Districts `031` and `061` are not among Chicago's 22 police districts, so they stay in the citywide totals but are left out of the district comparison.
- **Label harmonisation.** `CRIM SEXUAL ASSAULT` was merged into `CRIMINAL SEXUAL ASSAULT` (same IUCR codes). 35 location spelling pairs from a 2019–2020 label change were merged. Missing location descriptions (0.55%) became `UNKNOWN`.
- **Crime groups.** The 12 primary types with at least 1% of incidents keep their own label; the other 20 types (3.9%) form `OTHER (GROUPED)`.
- **No months removed.** All 2,922 days and 96 months have data, and no month falls outside the IQR bounds of the series. Unusual months are studied as anomalies instead.
- **Colour-blind-safe charts.** A fixed categorical colour order, one blue ramp for magnitudes and a blue–grey–red scale for decreases and increases.

## Main findings

- Mean monthly incidents fell from **22,238** before COVID to **17,632** during COVID (−20.7%) and recovered to **21,227** after it (−4.5% against pre-COVID).
- The seasonal pattern is stable in all periods: a peak in July, a low in February, a swing of about 5,500 incidents.
- Every month from March 2020 to August 2022 is anomalous. The deepest month is **April 2020 (−39%, z = −15.4)**; theft, battery and narcotics make up more than half of that drop.
- The crime mix changed. After COVID, **motor vehicle theft** is up 139% and weapons violations up 53%, while **narcotics** is down 60% and burglary down 32%.
- The COVID drop was largest in the downtown districts 1 and 18. In the long run districts 11 and 7 remain 20–30% below their pre-COVID level, while districts 12, 19 and 2 are above it.
- The arrest share fell from 20.4% to 12.6%. About a third of this is associated with the changed crime mix and the rest with lower arrest rates within crime groups. The domestic share rose during COVID (19.2% → 22.3%) and returned to 18.3% afterwards.

More detail is in [`docs/report_notes.md`](docs/report_notes.md).

## Limitations

The data contains *reported* incidents, so changes in reporting or police activity (for example narcotics enforcement) are part of the counts. Records can be reclassified after publication. Districts 031 and 061 could not be placed. The results describe associations and do not identify causes.

## License

[MIT](LICENSE)
