# Large-Scale Urban Mobility Analysis Using NYC Taxi Trip Data

**Course:** Introduction to Data Analysis and Visualization (IDAV)

**University:** University of Sarajevo, Faculty of Electrical Engineering

**Project topic:** 06 – Large-Scale Urban Mobility Analysis Using NYC Taxi Trip Data

## Project Overview

This project investigates urban mobility patterns in New York City using publicly available NYC Yellow Taxi trip records. The analysis focuses on taxi demand, trip duration, speed, spatial patterns, fares, tips, and outliers.

## Start here

**[Read the 14-page study (PDF)](report/IDAV_NYC_Yellow_Taxi.pdf)** · [Launch instructions](#installation)

[Integrated notebook](notebooks/09_integrated_study.ipynb) · [Findings and verification](report/STUDY_NOTES.md) · [Submission checklist](report/SUBMISSION.md)

**At similar distances, the median weekday card trip took twice as long at 11 am as at 5 am.** The meter fare rose by $4.90 in the same comparison. The two hours can have different routes and passengers.

![Weekday duration and meter fares for comparable trips](images/10_fare_duration.png)

**JFK leads in the recorded pickup counts by just 1,018.** Screening likely fare adjustments changes the ranking. The main analysis keeps the shared v1 records intact.

![Two leading pickup zones before and after screening](images/10_zone_sensitivity.png)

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
- `dashboard/` – Integrated study app in `dashboard/app.py`
- `report/` – Written report, team handoff, `tables/` and `figures/`
- `data/` – Local datasets (excluded from Git)
- `requirements.txt` – Python dependencies

## Installation

Clone the repository, open a terminal in the project directory, and install the dependencies:

```bash
pip install -r requirements.txt
```

Use Python 3.12. From the repository root:

```bash
python -m streamlit run dashboard/app.py
```

The overview and summaries work directly from the committed tables. To enable interactive maps and time filters, copy the entire shared v1 folder into `data/v1/` (containing `data/` and `reference/`). Alternatively, before launching the app, run this once in a clean clone:

```bash
python src/rebuild_local.py
```

This downloads about 150 MB of public TLC inputs, verifies the four source fingerprints and recreates the analytical layout. It refuses to replace an existing v1 directory. Local Parquet serialization may differ from the team Drive release. The legacy candidate checks in notebooks 04–06 apply only to the original files.

Open notebook 09 for the guided analysis. Its FULL option regenerates geographic and sensitivity tables and figures. Original 04–08 tables remain inputs. See [study notes](report/STUDY_NOTES.md) for reproducibility boundaries. The separate [legacy geography demo](geography/README.md) defaults to 2024. Use the integrated app above for the project.

## Reusable fare, tipping and outlier figures

The five verified, aggregated RQ4/RQ5 figure inputs are committed under `report/tables/`; their interactive HTML exports are under `report/figures/`. The reusable, data-driven Plotly implementations are in `src/rq4_rq5_figures.py`. See [figure integration instructions](report/README_RQ4_RQ5_REUSABLE_FIGURES.md). These functions use small aggregated CSV files, not the multi-million-row Parquet inputs.

## Deliverables

- Reproducible Jupyter Notebook
- Written report (12–15 pages)
- Interactive dashboard with geographic maps and time filters
- 4–5 research questions and approximately 10–15 visualizations
- Oral presentation and individual contribution statements

## Team Contributions

- **Tajra Halilović — Data quality and financial analysis:** data acquisition, conservative cleaning, RQ4/RQ5, reusable figures and versioned dataset publication.
- **Vanesa Ibrulj — Temporal demand and speed:** RQ1/RQ3 analyses, statistical comparisons and time-based plots.
- **Lamija Imširović — Geographic analysis and dashboard:** RQ2 maps, zone-to-zone flows and interactive exploration.

The report lists team contributions on page 14.
