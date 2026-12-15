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

Data preparation and dashboard execution instructions will be added as development progresses.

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

## Geographic analysis and dashboard

**Important distinction:** The January–February **2024** records below are a self-contained geography *demonstration*. They are **not** the May–June **2025** research dataset or final geographic results. Recompute geographic findings with the shared v1.0 files before integrating them into the final report.

The dashboard maps pickup and drop-off counts by TLC taxi zone and ranks the busiest zones. Filter by pickup date, pickup hour, or borough. Both map views use New York local pickup time so the same time filters apply to the same group of trips. The dashboard reports endpoints without a mapped zone separately.

Open **Zone-to-zone routes** to rank directed pickup-to-drop-off pairs by trip count. That view shares the pickup date and hour filters and has separate borough filters for each endpoint. Enable **Include trips within one zone** to add trips whose endpoints have the same zone ID.

### Setup and demo data

Use Python 3.11 or newer. From the repository root, install the project and dashboard dependencies.

```bash
python -m pip install -r requirements.txt -r geography/requirements.txt
```

Save the following files in `geography/data/`. Keep `taxi_zones.zip` intact.

| File | Use |
| --- | --- |
| [`taxi_zones.zip`](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip) | TLC zone boundaries, required for all runs |
| [`taxi_zone_lookup.csv`](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv) | TLC zone names and boroughs, required for all runs |
| [`yellow_tripdata_2024-01.parquet`](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet) | January 2024 yellow taxi records for the demo |
| [`yellow_tripdata_2024-02.parquet`](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-02.parquet) | February 2024 yellow taxi records for the demo |

Start the demo dashboard from the repository root.

```bash
python -m streamlit run geography/dashboard.py
```

### Run with the team's cleaned trips

For the final analysis, download or mount **both** v1.0 Parquet files from the shared Drive folder into your local, Git-ignored `data/` directory. Pass both file paths after `--` so the geographic app uses the **May–June 2025** project period.

```bash
python -m streamlit run geography/dashboard.py -- "data/yellow_taxi_core_v1_2025-05.parquet" "data/yellow_taxi_core_v1_2025-06.parquet"
```

The input needs a pickup timestamp, pickup zone ID, and drop-off zone ID. The [geography guide](geography/README.md) lists the accepted column names and explains the methods, limitations, and demo results.

Open the [geographic analysis notebook](geography/geographic_analysis.ipynb) in Jupyter for the maps, zone and route rankings, and coverage checks. Set the trip paths and study dates in the first code cell to reproduce the analysis for the team sample.
