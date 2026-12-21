# Large-Scale Urban Mobility Analysis Using NYC Taxi Trip Data

**Course:** Introduction to Data Analysis and Visualization (IDAV)

**University:** University of Sarajevo, Faculty of Electrical Engineering

**Project topic:** 06 – Large-Scale Urban Mobility Analysis Using NYC Taxi Trip Data

## Project Overview

This project investigates urban mobility patterns in New York City using publicly available NYC Yellow Taxi trip records. The analysis focuses on taxi demand, trip duration, speed, spatial patterns, fares, tips, and outliers.

## Research Questions

1. When does taxi demand peak, and how do weekdays differ from weekends?
2. Which zones produce the most pickups and drop-offs, and what are the main flows between zones?
3. How do average speed and trip duration change by time of day and zone?
4. How do fares, cost per mile, and tips vary with distance, time, and payment type?
5. What proportion of trips are invalid or outliers, and what patterns do they show?

## Data Source

Data is provided by the [NYC Taxi & Limousine Commission](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).

The project's selected study period is **May and June 2025**, using Yellow Taxi trip records, the official taxi-zone lookup, geographic boundaries, and the Yellow Taxi data dictionary (available from the TLC site; the PDF may be blocked for automated downloads).

Large datasets are excluded from Git version control and must be downloaded separately.

## Shared cleaned dataset: v1.0 (May–June 2025)

The version-pinned **v1.0** dataset contains **8,781,950 retained trips** from **8,914,805 source records**. The documented structural cleaning excludes **132,855** records, all for nonpositive trip duration in this two-month extraction. Unusual values such as negative fare amounts, zero recorded distance and Flex Fare transactions are flagged for metric-specific handling rather than all deleted.

| Source month | Source records | Retained in v1.0 |
| --- | ---: | ---: |
| May 2025 | 4,591,845 | 4,527,573 |
| June 2025 | 4,322,960 | 4,254,377 |
| **Total** | **8,914,805** | **8,781,950** |

**Download location:** Shared Google Drive folder `IDAV_NYC_Taxi_Analysis/shared_data/v1/` (access is granted separately from GitHub).

- `data/yellow_taxi_core_v1_2025-05.parquet`
- `data/yellow_taxi_core_v1_2025-06.parquet`
- `reference/taxi_zone_lookup.csv`, `reference/taxi_zones.zip`
- `docs/release_manifest_v1.json` (provenance, SHA-256 checksums and cleaning summary)

See **[team dataset handoff instructions](report/TEAM_DATASET_HANDOFF_v1.md)** for exact paths, safe reading instructions, analytical masks, and the next steps for RQ1–RQ3. The pre-release cleaning rules are retained as a **[historical review draft](report/DATA_CLEANING_POLICY_FOR_REVIEW.md)**. Version `v1.0` is a reproducible data-preparation release, **not a claim of unanimous team approval**. If the policy changes, issue `v2` and regenerate dependent results. Large Parquet data must not be committed to Git.

## Repository Structure

- `notebooks/` – Individual analysis notebooks and the final merged notebook
- `src/` – Shared data processing and visualization functions
- `geography/` – Geographic analysis and Streamlit zone dashboard (includes a separate 2024 demonstration)
- `dashboard/` – Reserved for later dashboard integration; the working geographic app is currently in `geography/dashboard.py`
- `report/` – Written report, team handoff, `tables/` and `figures/`
- `data/` – Local datasets (excluded from Git)
- `requirements.txt` – Python dependencies

## Installation

Clone the repository, open a terminal in the project directory, and install the dependencies:

```bash
pip install -r requirements.txt
```

Data preparation is documented in the team handoff; the completed RQ2 notebook and dashboard are documented in [the geography guide](geography/README.md).

## Reusable fare, tipping and outlier figures

The five verified, aggregated RQ4/RQ5 figure inputs are committed under `report/tables/`; their interactive HTML exports are under `report/figures/`. The reusable, data-driven Plotly implementations are in `src/rq4_rq5_figures.py`. See [figure integration instructions](report/README_RQ4_RQ5_REUSABLE_FIGURES.md). These functions use small aggregated CSV files, not the multi-million-row Parquet inputs.

## Deliverables

- Reproducible Jupyter Notebook
- Written report (12–15 pages)
- Interactive dashboard with geographic maps and time filters
- 4–5 research questions and approximately 10–15 visualizations
- Oral presentation and individual contribution statements

## Team Contributions

- **Data quality and financial analysis:** data acquisition, conservative cleaning, RQ4/RQ5, reusable figures and versioned dataset publication.
- **Temporal demand and speed:** RQ1/RQ3 analyses, statistical comparisons and time-based plots.
- **Geographic analysis and dashboard:** RQ2 maps, zone-to-zone flows and interactive exploration.

Individual names and the final contribution statement will be completed for the team submission.

## Geographic analysis and dashboard (Part C)

The geographic analysis uses the **same shared v1.0 May–June 2025 release** as the other workstreams. Its full dashboard has shared main filters and jump links for Zones & maps, Routes & flows, and Data & downloads. Endpoint maps, route connections, both top-ten rankings, borough flows and supporting data remain visible and accessible. It includes pickup/drop-off maps and rankings, directed zone-to-zone connections, borough flows, coverage checks, downloadable tables and a Streamlit dashboard with date, pickup-hour, weekday/weekend and area filters.

From the repository root:

```bash
python -m pip install -r requirements.txt -r geography/requirements.txt
python -m streamlit run geography/dashboard.py
```

Place the shared release under `data/v1/`, preserving its `data/`, `reference/` and `docs/` folders. The [geography guide](geography/README.md) gives the download link, exact layout, custom-input options and methods. Large inputs stay Git-ignored.

- [Executable RQ2 notebook](geography/geographic_analysis.ipynb)
- [Geographic report section](report/IDAV_geographic_analysis_report.md)
- [Part C presentation notes, Bosnian](report/C_PREZENTACIJA_BILJESKE.md)
- Aggregated results: `report/tables/09_*`; four interactive/static figures: `report/figures/09_rq2_figure_*`

Reproduce the report artifacts with `python -m geography.project_analysis --png`. Run the cohort and UI checks with `python -m unittest geography.test_geography -v`. No map API key is needed. The old January–February 2024 example is accessible only with `--demo` and is excluded from project findings.
