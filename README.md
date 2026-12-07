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
