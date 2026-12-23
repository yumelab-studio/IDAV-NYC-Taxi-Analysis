# NYC taxi geography and dashboard

[Integrated dashboard](../dashboard/app.py) · [Run the full study](../README.md#run-locally) · [Standalone dashboard](#start-the-dashboard)

**RQ2** · Which TLC taxi zones recorded the most pickups and drop-offs? Which directed routes carried the most trips, and how did the rankings change by pickup date and hour?

The default analysis and dashboard use the **shared v1.0 release for May–June 2025**. The January–February 2024 example is available only with `--demo` and is not part of the project results.

## Setup

Use Python 3.12 for the shared project environment. Run these commands from the repository root.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r geography/requirements.txt
```

On Windows activate the environment with `.venv\Scripts\activate` instead.

Download the existing release from the [team's shared v1 folder](https://drive.google.com/drive/folders/1M8nsfw9jRGpfU5DGzstspFjefHzuXo59), preserving this layout:

```text
data/v1/
├── data/
│   ├── yellow_taxi_core_v1_2025-05.parquet
│   └── yellow_taxi_core_v1_2025-06.parquet
├── reference/
│   ├── taxi_zone_lookup.csv
│   └── taxi_zones.zip
└── docs/
    └── release_manifest_v1.json
```

Keep the boundary ZIP intact. The two large Parquet inputs and reference files are local, Git-ignored data. Do not commit them or alter the version-pinned release. See [dataset handoff](../report/TEAM_DATASET_HANDOFF_v1.md) for the cleaning policy and access details.

## Start the dashboard

```bash
python -m streamlit run geography/dashboard.py
```

Open the address printed by Streamlit, usually `http://localhost:8501`. The full analysis is on one page. Jump links take you straight to **Zones & maps**, **Routes & flows** and **Data & downloads**, with a return link to the filters after every section.

### Main controls

- **Show:** Pickups (trip origins) or Drop-offs (destinations).
- **Area:** All areas or one borough/airport area. For Pickups it selects origins; for Drop-offs it selects destinations.
- **Time of day:** All day, Morning (08:00–09:59), Evening (17:00–20:59), or Custom hours.
- **Dates & weekdays:** change the pickup date range and weekday/weekend selection.
- **Reset view:** restores all main and route choices to the full-period Pickup view.

All time controls use recorded trip start in New York. Both ends of an hour range are inclusive. The active date/hour caption confirms your selection.

### Zones & maps

The selected endpoint map automatically centers on its area and shows recorded trip counts per zone. The ten busiest zones are ranked below it, with mapped trip and active-zone counters. The color scale rescales to the selected view; use exact counts for comparisons.

### Routes & flows

The **route map is always displayed** when matching connections exist, alongside the ten busiest directed connections and the borough-to-borough heatmap. No extra-maps switch is required.

The main Area control chooses one endpoint. In Pickup view, **Destination area** chooses the other; in Drop-off view, **Origin area** does so. For example, Pickups + Area Queens + Destination Manhattan selects Queens → Manhattan trips. A visible From → To caption confirms the two choices. **Include trips within one zone** applies consistently to the route map, ranking and heatmap.

Reverse directions count separately. Green markers show origins and orange markers destinations. Lines connect zone centers and do not reconstruct roads. The map fits the displayed connections. Unmapped route counts are reported before area and same-zone filters.

### Data & downloads

Pickup and drop-off coverage, all matching zone counts, all matching directed connections, sequential cohort accounting, source filenames and method limitations are visible here. Zone and connection tables have CSV download buttons. Coverage uses all areas within the active time window because unknown endpoints cannot be assigned to a borough.

Empty selections show zero counts and clear messages. All analysis views and controls remain available; the jump links organize navigation. No map API key or external map tiles are required.

### Explicit custom inputs

```bash
python -m streamlit run geography/dashboard.py -- "path/to/cleaned_may.parquet" "path/to/cleaned_june.parquet" --boundaries "path/to/taxi_zones.zip" --lookup "path/to/taxi_zone_lookup.csv"
```

Custom CSV/Parquet files must contain `eligible_spatial` plus pickup timestamp, pickup zone and drop-off zone fields. Accepted timestamp aliases are `pickup_datetime`, `tpep_pickup_datetime` and `lpep_pickup_datetime`; zone aliases are `PULocationID`/`pickup_zone_id`/`pickup_location_id` and `DOLocationID`/`dropoff_zone_id`/`dropoff_location_id`. Names are case-insensitive.

Naive timestamps are interpreted as NYC clock time; consistently timezone-aware inputs are converted to America/New_York. Duplicate input paths are rejected. Use the cleaned shared release for the project results.

## Reproduce the notebook, tables and figures

Open `geography/geographic_analysis.ipynb` with the environment above. It runs from the repository root or from `geography/`, verifies the release, calculates RQ2 and exports the results. It uses the same functions as the dashboard.

For a command-line run:

```bash
python -m geography.project_analysis --png
```

This command checks the team release manifest and monthly row counts before exporting the following files.

- The [geographic report](../report/IDAV_geographic_analysis_report.md) explains the RQ2 findings and limitations.
- Six [detailed CSV tables](../report/tables/) cover zone totals, directed routes, morning routes, endpoint coverage, monthly totals and borough flows. The [summary](../report/tables/09_geography_summary.json) records inputs and software versions.
- The [four geography figures](../report/figures/) each have an interactive HTML version and a static PNG version.

The [integrated study](study.py) produces three additional tables, `09_zones.csv`, `09_routes.csv` and `09_airports.csv`. See the [Bosnian presentation notes](../report/C_PREZENTACIJA_BILJESKE.md) for a walkthrough of the standalone dashboard.

HTML exports share the local `plotly.min.js`. Keep it beside the HTML files when copying them for offline viewing. PNG export uses Matplotlib and does not require Chrome, Kaleido or a map API key.

## Verified findings for May–June 2025

The shared release contains **8,781,950 trips**. After excluding 21 records whose pickup is outside the study dates, **8,781,929** trips form the spatial cohort; no further rows are excluded by the stored spatial mask in this extraction. There are **263 mapped zones**, **8,715,904 trips with two mapped endpoints**, and **66,025 trips with at least one unmapped endpoint**. Same-zone trips account for **387,597** of the trips with two mapped endpoints.

The most frequent distinct-zone connection is **Upper East Side South → Upper East Side North**, with **52,832 trips**. The full results, map coverage, endpoint leaders and interpretation are in the report; use its explicit denominators when quoting percentages.

## Validation

```bash
python -m unittest geography.test_geography -v
```

The checks cover sequential exclusion accounting, polygon coverage and zero-count zones, directed pairs, same-zone and borough filters, date/hour/weekend and empty selections, CSV/Parquet agreement, duplicate/missing-eligibility errors, timezone conversion and a Streamlit interaction test. The UI integration check needs the official reference files; the remaining checks use controlled local fixtures.

## Optional 2024 demonstration

Download January and February 2024 Yellow Taxi files into `geography/data/`, then opt in explicitly:

```bash
python -m streamlit run geography/dashboard.py -- --demo
```

The default reference paths still use `data/v1/reference/`; use `--boundaries` and `--lookup` to override them. Demo data are available from [NYC TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). The dashboard labels this mode as outside the 2025 study. No 2024 results enter the report.

## Interpretation

Counts are recorded trips per zone, not geographic density, unmet demand or all urban travel. Polygon areas differ. Lookup IDs such as Unknown (264) and Outside of NYC (265) can be valid lookup entries while lacking map geometry. Endpoints and routes therefore have different coverage denominators. For the static report maps both endpoints share one scale; dashboard scales adjust to the selected view. The data are observational vendor records for two months of one taxi service.
