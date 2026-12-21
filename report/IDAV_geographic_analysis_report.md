# RQ2 — Geographic zones, maps and interactive dashboard

**Study:** NYC Yellow Taxi, 1 May–30 June 2025. **Input:** shared dataset v1.0, the same release used by RQ1/RQ3 and RQ4/RQ5.

## Research question and method

Which taxi zones produce the most pickups and drop-offs, and what are the main flows between zones?

The two version-pinned files contain **8,781,950 retained trips**. Both files and the reference files were verified against the release manifest using SHA-256; their row counts match the data owner's release. No additional fare, tip, speed or distance thresholds were imposed for geography. Flex Fare and unusual financial values remain represented when the stored spatial eligibility flag permits them.

We use recorded pickup timestamps in New York local time, keep pickups from 1 May through 30 June inclusive, and require `eligible_spatial=True`. The sequential accounting is:

| Step | Trips |
| --- | ---: |
| Shared v1.0 records | 8,781,950 |
| Excluded: unusable pickup timestamp | 0 |
| Excluded next: pickup outside May–June 2025 | 21 |
| Excluded next: spatial eligibility is false or missing | 0 |
| **Spatial analysis cohort** | **8,781,929** |

Trips are aggregated in batches by pickup date, pickup hour and the ordered origin–destination zone pair. Both endpoint maps use this same cohort: a drop-off map filtered to 08:00 describes destinations of trips **starting** in that hour, rather than trips ending then. The official polygons are repaired where needed, dissolved to one feature per zone ID, and reprojected to WGS84. The result contains 263 distinct mapped zones.

## Map coverage and busiest zones

8,763,761 pickup endpoints (99.79%) and 8,724,168 drop-off endpoints (99.34%) match a polygon. The remaining 18,168 pickups and 57,761 drop-offs are reported separately, never assigned to an arbitrary zone. In particular, lookup IDs such as Unknown (264) and Outside of NYC (265) can pass lookup validation without having a map polygon.

![Pickup and drop-off maps](figures/09_rq2_figure_01_pickup_dropoff_maps.png)

*Figure C1. Recorded trips per zone, with one shared color scale for both endpoints. These are raw counts per zone, not counts per unit area or population.*

**JFK Airport** has the most pickups (379,165); **Upper East Side South** has the most drop-offs (344,853). The ten busiest pickup zones account for 33.5% of mapped pickups; the ten busiest drop-off zones account for 29.6% of mapped drop-offs. These separate rankings show where recorded taxi activity is concentrated and whether a zone acts more strongly as an origin or destination.

![Busiest origin and destination zones](figures/09_rq2_figure_02_busiest_zones.png)

*Figure C2. Union of the ten busiest pickup zones and ten busiest drop-off zones, ordered by their combined endpoint counts. `net_pickups` in the supporting table means pickups minus drop-offs; it does not measure unmet demand or vehicle availability.*

### Top pickup zones

| Zone | Borough | pickup_trips |
| --- | --- | --- |
| JFK Airport | Queens | 379,165 |
| Upper East Side South | Manhattan | 378,147 |
| Midtown Center | Manhattan | 357,315 |
| Upper East Side North | Manhattan | 330,365 |
| Times Sq/Theatre District | Manhattan | 263,536 |
| Midtown East | Manhattan | 257,641 |
| Penn Station/Madison Sq West | Manhattan | 255,253 |
| Lincoln Square East | Manhattan | 247,679 |
| LaGuardia Airport | Queens | 238,626 |
| Murray Hill | Manhattan | 230,387 |

### Top drop-off zones

| Zone | Borough | dropoff_trips |
| --- | --- | --- |
| Upper East Side South | Manhattan | 344,853 |
| Upper East Side North | Manhattan | 342,739 |
| Midtown Center | Manhattan | 305,463 |
| Times Sq/Theatre District | Manhattan | 263,992 |
| Murray Hill | Manhattan | 237,933 |
| Midtown East | Manhattan | 229,624 |
| East Chelsea | Manhattan | 221,887 |
| Lincoln Square East | Manhattan | 216,530 |
| Upper West Side South | Manhattan | 214,125 |
| Clinton East | Manhattan | 203,357 |

## Directed zone-to-zone flows

**8,715,904 trips** have two mapped endpoints. Of these, 387,597 (4.45%) begin and end within one taxi zone. The distinct-zone ranking therefore describes **8,328,307 trips across 45,190 ordered pairs**. Reversing the endpoints creates a different route.

The busiest distinct-zone route is **Upper East Side South → Upper East Side North**, with **52,832 trips**. For the illustrative 08:00–09:59 pickup window, the busiest route is **Upper East Side North → Upper East Side South** (4,859 trips). This comparison is descriptive: it does not establish a commuting purpose or explain the causes of the pattern.

![Top directed routes](figures/09_rq2_figure_03_directed_routes.png)

*Figure C3. The ten busiest directed pairs between distinct mapped zones. 66,025 cohort trips have at least one endpoint without geometry and cannot be assigned to a mapped route.*

| pickup_zone | dropoff_zone | trips |
| --- | --- | --- |
| Upper East Side South | Upper East Side North | 52,832 |
| Upper East Side North | Upper East Side South | 45,094 |
| Midtown Center | Upper East Side South | 25,499 |
| Upper East Side South | Midtown Center | 24,082 |
| Midtown Center | Upper East Side North | 20,438 |
| Upper East Side South | Midtown East | 18,748 |
| Lincoln Square East | Upper West Side South | 18,206 |
| Upper East Side North | Midtown Center | 18,144 |
| Upper West Side South | Lincoln Square East | 17,366 |
| Upper West Side South | Upper West Side North | 16,742 |

![Borough flows](figures/09_rq2_figure_04_borough_flows.png)

*Figure C4. Pickup borough on rows and drop-off borough on columns. Includes same-zone trips and all 8,715,904 trips with two mapped endpoints; hence its denominator differs from C3. EWR follows the TLC lookup's separate airport-area label.*

Manhattan-to-Manhattan trips number **6,942,284**, or **79.7%** of all trips with two mapped endpoints. This is a statement about the observed Yellow Taxi sample and should not be generalized to all travel in NYC.

## Interactive dashboard and reproducibility

Run `python -m streamlit run geography/dashboard.py` from the repository root. The default is the official May–June 2025 release. Main controls select Pickups/Drop-offs, Area and Time of day, with dates, weekday/weekend and Reset view available. Jump links organize Zones & maps, Routes & flows, and Data & downloads. The endpoint map and ten-zone ranking, route map, ten-route ranking and borough heatmap are all displayed. Area selects origins in Pickup view and destinations in Drop-off view; the route section selects the other endpoint independently. Its same-zone option applies to the route map, ranking and heatmap. Full tables, coverage, cohort accounting and CSV downloads remain accessible. Route-map lines connect zone centers rather than reconstructing road paths.

Reproduce the tables, interactive HTML and this report with `python -m geography.project_analysis`. Add `--png` to export the four publication figures with Matplotlib; no browser or map token is needed. `geography/geographic_analysis.ipynb` presents the same computations as an executable notebook. All numerical outputs are in `report/tables/09_*.csv` and `report/tables/09_geography_summary.json`. HTML figures use a shared local `plotly.min.js`, so keep that file alongside them for offline viewing.

## Limitations

The analysis covers two months of Yellow Taxi records, not all seasons, all taxi services or all NYC transport. Vendor-reported timestamps and zone IDs can contain errors. Lookup validation does not imply polygon coverage, and route coverage requires both endpoints. Zone counts depend on unequal geographic areas and are not density measures. A zone pair identifies recorded endpoints, not the streets used, travel purpose, causal effects or unmet requests. Daily and hourly filters use trip start time consistently. The weekday/weekend filter describes calendar days; it does not remove public holidays. The separate 2024 demonstration is not used in these findings.

## Sources and contribution

- [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page): May and June 2025 Yellow Taxi records, official lookup and zone boundaries.
- Team release v1.0: `report/TEAM_DATASET_HANDOFF_v1.md` and the downloaded `data/v1/docs/release_manifest_v1.json`.

**Part C contribution:** spatial cohort validation; pickup/drop-off maps and rankings; directed zone and borough flow analysis; geographic dashboard and filters; reproducible notebook, tables, figures and this report section.
