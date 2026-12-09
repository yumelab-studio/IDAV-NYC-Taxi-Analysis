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

Data is provided by the [NYC Taxi & Limousine Commission] (https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).

The project uses two consecutive months of Yellow Taxi trip records, alongside taxi zone lookup data, geographic zone boundaries, and the Yellow Taxi data dictionary. The selected months will be confirmed by the team.

Large datasets are excluded from Git version control and must be downloaded separately.

## Repository Structure

- `notebooks/` – Individual analysis notebooks and the final merged notebook
- `src/` – Shared data processing and visualization functions
- `dashboard/` – Interactive dashboard application
- `report/` – Written report and exported visualizations
- `data/` – Local datasets (excluded from Git)
- `requirements.txt` – Python dependencies

## Installation

Clone the repository, open a terminal in the project directory, and install the dependencies:

```bash
pip install -r requirements.txt
```

Data preparation and dashboard execution instructions will be added as development progresses.

## Deliverables

- Reproducible Jupyter Notebook
- Written report (12–15 pages)
- Interactive dashboard with geographic maps and time filters
- 4–5 research questions and approximately 10–15 visualizations
- Oral presentation and individual contribution statements

## Team Contributions

- **Person A:** Data preparation, fares, tips, and outlier analysis
- **Person B:** Temporal demand, speed, and trip duration analysis
- **Person C:** Geographic analysis and interactive dashboard

Team member names and final responsibilities will be added once confirmed.

## Geographic analysis and dashboard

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

For the final analysis, use the same cleaned trip data and two-month period as the project notebook. Pass the cleaned CSV or Parquet path after `--`. You can also pass separate files for each month.

```bash
python -m streamlit run geography/dashboard.py -- "data/cleaned_trips.parquet"
```

The input needs a pickup timestamp, pickup zone ID, and drop-off zone ID. The [geography guide](geography/README.md) lists the accepted column names and explains the methods, limitations, and demo results.

Open the [geographic analysis notebook](geography/geographic_analysis.ipynb) in Jupyter for the maps, zone and route rankings, and coverage checks. Set the trip paths and study dates in the first code cell to reproduce the analysis for the team sample.
