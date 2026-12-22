![NYC Yellow Taxi. Pickup activity by zone in May and June 2025.](images/overview/banner.png)

[![Report, 14 pages](images/overview/report.svg)](report/IDAV_NYC_Yellow_Taxi.pdf)
[![Python 3.12](images/overview/python.svg)](#run-locally)
[![Streamlit dashboard](images/overview/app.svg)](#dashboard)
[![Data from NYC TLC](images/overview/data.svg)](#data-and-methods)
[![MIT license](images/overview/license.svg)](LICENSE)

**[Read the report](report/IDAV_NYC_Yellow_Taxi.pdf)** · [Open the notebook](notebooks/09_integrated_study.ipynb) · [Browse 15 figures](images/README.md) · [Run locally](#run-locally) · [Meet the team](#team)

# NYC Yellow Taxi

How much does pickup time matter for a trip of two to three miles? Across **61 days** of New York City Yellow Taxi records, weekday card trips in this distance band took about twice as long at 11 am as at 5 am. The median fare was **$4.90 higher**.

| Pickup hour | Records | Median distance | Median duration | Median meter fare |
| --- | ---: | ---: | ---: | ---: |
| 05:00 | 2,147 | 2.44 mi | 9.72 min | $13.50 |
| 11:00 | 26,624 | 2.38 mi | 19.92 min | $18.40 |

Both rows use standard-rate weekday credit card records with positive charges, valid motion and distances from 2 to under 3 miles. Routes can differ between hours. [See all 24 hours and both payment methods](report/tables/10_weekday_fare_duration.csv).

## Dashboard

[![Overview showing the payment selector, duration and fare charts](images/overview/dashboard.png)](dashboard/app.py)

Switch between card and cash in **Overview**. In **RQ2**, choose pickup dates, hours and day type, then switch endpoints. The map and route ranking respond to those controls. The reference tables and remaining views show the full study period.

## Five questions, five findings

| Question | What the records show | Evidence |
| --- | --- | --- |
| **01** When do pickups peak? | Both day types peak at 18:00. Weekend pickups are more than twice as frequent at midnight. | [Hourly profiles](images/07_rq1_figure_01_trips_by_hour.png) |
| **02** Which zones lead? | JFK leads pickups by 1,018 records. Upper East Side South leads drop-offs. | [Zone counts](report/tables/09_zones.csv) |
| **03** How does speed change? | Midday speed was lower than night speed in all 67 qualifying weekday pickup zones. | [Zone comparison](images/08_rq3_figure_03_zone_speed.png) |
| **04** How do prices and tips vary? | Both card and cash median fares were $16.30 for trips over 2 through 3 miles. TLC records card tips only. | [Fares](images/04_rq4_figure_01_median_metered_fare.png) · [Tips](images/04_rq4_figure_03_recorded_card_tips_heatmap.png) |
| **05** Which records stand out? | 1.49% failed structural checks. Among 5,762,953 eligible records with a price reference, 5.34% fell outside the 1.5 IQR fences. | [Quality checks](report/tables/05_rq5_monthly_summary.csv) |

## Where the ranking changes

![Pickup and drop-off counts across 263 taxi zones on a shared scale](images/09_zone_counts.png)

The cover highlights zones with at least 200,000 pickups in yellow. Both maps above use the same count scale. Each endpoint is counted when its own zone is known.

We found **135,195 pairs** with matching vendor, timestamps, zones and distance, and opposite fares that nearly cancel. Omitting the negative entry in each pair changes the leading pickup zone. The 18:00 peak also survived a separate one-per-key check. Without a unique ride ID, we retain the original records and report both checks.

![JFK and Upper East Side South swap ranks under the adjustment screen](images/10_zone_sensitivity.png)

[Study notes and robustness checks](report/STUDY_NOTES.md) · [Directional flows](report/tables/09_routes.csv) · [Airport flows](report/tables/09_airports.csv)

## Run locally

Use **Python 3.12** from the project root. On Windows, open PowerShell in the folder containing this README. These commands use a virtual environment without changing the PowerShell execution policy.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

<details>
<summary>macOS and Linux</summary>

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run dashboard/app.py
```

</details>

The overview, summary plots and route tables work from a clean clone. For the interactive map and time filters use **one** of these options, then relaunch the app.

- **Team copy.** Copy the entire shared Drive folder `IDAV_NYC_Taxi_Analysis/shared_data/v1/` into `data/v1/`. Keep the nested `data/` and `reference/` folders. [File names and manifest](report/TEAM_DATASET_HANDOFF_v1.md).
- **Local rebuild.** In a fresh clone without `data/v1/`, run `.\.venv\Scripts\python.exe src/rebuild_local.py` on Windows or `.venv/bin/python src/rebuild_local.py` on macOS/Linux. This downloads about 150 MB of public inputs, verifies source fingerprints and refuses to replace an existing v1 directory.

## Data and methods

[NYC TLC trip records](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) · [Yellow Taxi dictionary](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf) · [Zone lookup](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv) · [Boundaries](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip)

| Source month | Input | Excluded | Retained |
| --- | ---: | ---: | ---: |
| May 2025 | 4,591,845 | 64,272 | 4,527,573 |
| June 2025 | 4,322,960 | 68,583 | 4,254,377 |
| **Total** | **8,914,805** | **132,855** | **8,781,950** |

All structural exclusions in these files involved nonpositive duration. RQ1 and RQ2 exclude 21 out-of-period pickups. RQ3 restricts the sample further to 8,504,206 motion-eligible records. Financial and quality summaries use the source months and metric-specific filters. The joint comparison at the top uses [2, 3) miles. The original RQ4 table uses (2, 3] miles.

### Repository guide

| Location | What to open |
| --- | --- |
| [Notebooks](notebooks/) | Start with [09](notebooks/09_integrated_study.ipynb). Its default tour reads summaries. FULL rebuilds the geographic and sensitivity outputs and still uses earlier tables. |
| [Dashboard](dashboard/app.py) | The May–June 2025 Streamlit entry point for all five questions. |
| [Geography](geography/study.py) | Study maps and directed routes. The [standalone demo](geography/README.md) uses 2024 by default. |
| [Source code](src/) | Shared cleaning, local reconstruction, charts and statistical checks. |
| [Figures](images/README.md) | Static charts, interactive HTML and export commands. |
| [Report](report/) | [PDF](report/IDAV_NYC_Yellow_Taxi.pdf), [summary tables](report/tables/), [team checklist](report/SUBMISSION.md) and [historical drafts](report/archive/). |

The local rebuild can produce different Parquet bytes from the original Drive release. Notebooks 04–06 verify the original candidate files. Keep large datasets outside Git and version changes to the cleaning rules separately.

## Team

**University of Sarajevo · Faculty of Electrical Engineering · DSAI**  
Introduction to Data Analysis and Visualization · Topic 06 · Large-Scale Urban Mobility Analysis Using NYC Taxi Trip Data

| Contributor | Focus |
| --- | --- |
| Tajra Halilović | Data acquisition, quality checks, dataset release, fares, tips and outliers |
| Lamija Imširović | Geographic analysis, taxi zone maps, directed routes and map controls |
| Vanesa Ibrulj | Demand, speed, duration, daily comparisons and temporal visualizations |
