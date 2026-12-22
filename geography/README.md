# NYC taxi zones and dashboard

> **May–June 2025 study** · [Integrated dashboard](../dashboard/app.py) · [Setup](../README.md#run-locally). The instructions below describe the separate 2024 demonstration.

Which TLC taxi zones recorded the most pickups and drop-offs? Which pickup-to-drop-off pairs carried the most trips, and how do the rankings change by pickup date and hour?

## Run the dashboard

Use Python 3.11 or newer and run this command from the geography directory.

```text
python -m pip install -r requirements.txt
```

Place these files in the `data/` folder next to `dashboard.py`. Keep the shapefile ZIP intact.

| File | Download |
| --- | --- |
| `taxi_zones.zip` | [TLC taxi-zone boundaries](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip) |
| `taxi_zone_lookup.csv` | [TLC taxi-zone names and boroughs](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv) |
| `yellow_tripdata_2024-01.parquet` | [Yellow taxi trips, January 2024](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet) |
| `yellow_tripdata_2024-02.parquet` | [Yellow taxi trips, February 2024](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-02.parquet) |

```text
python -m streamlit run dashboard.py
```

Use **Zone-to-zone routes** to see the ten busiest directed pairs. The pickup date and hour filters apply to both dashboard views. The route tab has separate pickup and drop-off borough filters and an option to include trips within one zone.

The two months are a demo. For the submission, run the dashboard with the team's cleaned trip data. Use the same two-month sample and cleaning rules as the main notebook.

```text
python -m streamlit run dashboard.py -- "../data/cleaned_trips.parquet"
```

The dashboard accepts one or more CSV or Parquet paths and ignores case in column names. Each file needs the three fields listed below.

| Meaning | Accepted column names |
| --- | --- |
| Trip start in New York local time | `pickup_datetime`, `tpep_pickup_datetime`, or `lpep_pickup_datetime` |
| Pickup zone ID | `PULocationID`, `pickup_zone_id`, or `pickup_location_id` |
| Drop-off zone ID | `DOLocationID`, `dropoff_zone_id`, or `dropoff_location_id` |

Open `geographic_analysis.ipynb` in Jupyter to generate the pickup and drop-off maps, zone rankings, route rankings, and coverage counts. It also compares the busiest zones and routes for an example morning window. Its first code cell controls the data source and study dates. When moving these cells into a notebook at the repository root, change the import to `from geography.zone_analysis import ...`.

## Demo results

The January–February 2024 demo covers 5,972,131 yellow taxi trips with a pickup in that period. Midtown Center recorded the most pickups (290,556), and Upper East Side North recorded the most drop-offs (282,549). The maps matched 5,949,019 pickup endpoints (99.61%) and 5,918,140 drop-off endpoints (99.10%) to taxi-zone boundaries. Recompute these figures with the team’s cleaned dataset for the written report.

The most frequent route between distinct zones was Upper East Side South → Upper East Side North (42,907 trips). Upper East Side North → Upper East Side South ranked second overall (38,010 trips) and first among trips starting from 08:00 through 09:59 (4,595 trips). The morning ranking shows why the direction and pickup window matter when comparing routes.

## Geographic methods and limitations

We matched pickup and drop-off zone IDs to TLC zone names and boundaries. The visualization counts each trip once at the selected endpoint and shades its zone by trip count. Both map views use the same pickup-date and pickup-hour filters so they describe the origins and destinations of trips that started in the same period. For example, the drop-off map with the pickup hour set to 08 shows where trips that started from 08:00 through 08:59 ended.

Route counts group trips by the ordered pair of pickup and drop-off zone IDs. Reverse trips count as a separate route. The default ranking includes trips between different mapped zones. The route view reports how many trips in the selected dates and hours are missing at least one mapped endpoint. The analysis describes trip endpoints at the taxi-zone level.

Endpoints with unusable IDs or without a corresponding polygon are reported separately. A mapped zone with no matching trips has a count of zero. The rankings describe recorded trips for one taxi service in the selected two-month window. They are sensitive to the study period and the team's cleaning rules. Raw counts reflect the volume of recorded trips in each zone. Zone sizes vary, so the maps should be read as counts per zone. The color scale adjusts with the selected view, so compare the numeric counts across views.

The trip records and zone files are published by the [NYC Taxi and Limousine Commission](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
