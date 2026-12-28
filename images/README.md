# NYC Yellow Taxi | Figure gallery

[Study report](../report/IDAV_NYC_Yellow_Taxi.pdf) · [Dashboard setup](../README.md#run-locally) · [Source tables](../report/tables/)

All times are local to New York. Open a PNG for the full resolution. Use the [Python dashboard](https://idav-nyc-yellow-taxi.streamlit.app/) for interactive exploration. For the five optional HTML exports, download them and open them in a browser with internet access for Plotly. GitHub shows the HTML source.

## RQ1 · Demand

### Trips by hour

[![Trips by hour](07_rq1_figure_01_trips_by_hour.png)](07_rq1_figure_01_trips_by_hour.png)

### Weekday hour heatmap

[![Weekday hour heatmap](07_rq1_figure_02_weekday_hour_heatmap.png)](07_rq1_figure_02_weekday_hour_heatmap.png)

### Daily trips

[![Daily trips](07_rq1_figure_03_daily_trips.png)](07_rq1_figure_03_daily_trips.png)

## RQ2 · Taxi zones

### Zone counts

[![Zone counts](09_zone_counts.png)](09_zone_counts.png)

- [Endpoint maps](../report/figures/09_rq2_figure_01_pickup_dropoff_maps.png)
- [Busiest zones](../report/figures/09_rq2_figure_02_busiest_zones.png)
- [Directed routes](../report/figures/09_rq2_figure_03_directed_routes.png)
- [Borough flows](../report/figures/09_rq2_figure_04_borough_flows.png)

## RQ3 · Speed and duration

### Speed by hour

[![Speed by hour](08_rq3_figure_01_speed_by_hour.png)](08_rq3_figure_01_speed_by_hour.png)

### Duration of trips from 2 to under 3 miles

[![Duration 2 to 3 miles](08_rq3_figure_02_duration_2_to_3_miles.png)](08_rq3_figure_02_duration_2_to_3_miles.png)

### Zone speed

[![Zone speed](08_rq3_figure_03_zone_speed.png)](08_rq3_figure_03_zone_speed.png)

### Trips and speed

[![Trips and speed](08_rq3_figure_04_trips_and_speed.png)](08_rq3_figure_04_trips_and_speed.png)

## RQ4 · Fares and tips

### Median metered fare

[![Median metered fare](04_rq4_figure_01_median_metered_fare.png)](04_rq4_figure_01_median_metered_fare.png)

[Interactive HTML](../report/figures/04_rq4_figure_01_median_metered_fare.html)

### Fare per mile

[![Fare per mile](04_rq4_figure_02_fare_per_mile.png)](04_rq4_figure_02_fare_per_mile.png)

[Interactive HTML](../report/figures/04_rq4_figure_02_fare_per_mile.html)

### Recorded card tips heatmap

[![Recorded card tips heatmap](04_rq4_figure_03_recorded_card_tips_heatmap.png)](04_rq4_figure_03_recorded_card_tips_heatmap.png)

[Interactive HTML](../report/figures/04_rq4_figure_03_recorded_card_tips_heatmap.html)

## RQ5 · Quality checks

### Review flags by month

[![Review flags by month](05_rq5_figure_01_review_flags_by_month.png)](05_rq5_figure_01_review_flags_by_month.png)

[Interactive HTML](../report/figures/05_rq5_figure_01_review_flags_by_month.html)

### Outliers by hour distance

[![Outliers by hour distance](05_rq5_figure_02_outliers_by_hour_distance.png)](05_rq5_figure_02_outliers_by_hour_distance.png)

[Interactive HTML](../report/figures/05_rq5_figure_02_outliers_by_hour_distance.html)

## Cross-question comparisons

### Weekday duration and meter fare

[![Fare duration](10_fare_duration.png)](10_fare_duration.png)

### Pickup rank under two counting rules

[![Zone sensitivity](10_zone_sensitivity.png)](10_zone_sensitivity.png)

## Same endpoints, similar distances

[![Time and fare gaps across 73 matched groups](11_matched_routes.png)](../report/tables/11_matched_routes.csv)

[Compare hours](overview/compare.png) · [Explore groups](overview/matched.png) · [Sensitivity checks](../report/tables/11_matching_checks.csv)

## Rebuild the charts

From the project root with the project environment active, install the optional browser dependency for exporting PNGs. These commands rebuild the twelve RQ1, RQ3, RQ4 and RQ5 charts, the five HTML files and the two cross-question figures. The static zone map uses the counts in [09_zones.csv](../report/tables/09_zones.csv) and TLC polygons.

```bash
python -m pip install playwright
python -m playwright install chromium
python src/export_charts.py
python src/story_figure.py
# Requires v1 and the published 09 zone table
python src/matched_routes.py
```

The [geographic study](../geography/study.py) reads the full v1 inputs. Use the [integrated app](../dashboard/app.py) for interactive zone filters.
