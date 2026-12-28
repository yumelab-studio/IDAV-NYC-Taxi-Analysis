"""Reproduce RQ2 tables, figures and report from the team's pinned v1 release.

Run from the repository root: python -m geography.project_analysis [--png]
"""

from dataclasses import dataclass
from importlib.metadata import version
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pyarrow.parquet as pq

from .zone_analysis import (
    LOOKUP_FILE, PROJECT_DATES, PROJECT_FILES, RELEASE_DIR, ROOT, ZONE_FILE,
    borough_flow_chart, borough_flows, load_trip_activity, load_zones,
    ranked_routes, summarize_routes, summarize_zones, zone_map,
)


EXPECTED_ROWS = {"2025-05": 4_527_573, "2025-06": 4_254_377}
FIGURE_NAMES = (
    "09_rq2_figure_01_pickup_dropoff_maps",
    "09_rq2_figure_02_busiest_zones",
    "09_rq2_figure_03_directed_routes",
    "09_rq2_figure_04_borough_flows",
)


@dataclass
class GeographicResults:
    tables: dict
    figures: dict
    summary: dict


def file_sha256(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def verify_release(release_dir=RELEASE_DIR):
    """Validate the local copies against the release owner's manifest."""
    release_dir = Path(release_dir)
    manifest = json.loads((release_dir / "docs/release_manifest_v1.json").read_text())
    if manifest["release_version"] != "v1.0":
        raise ValueError("This analysis is pinned to the team's v1.0 release.")
    verified = {}
    for month, expected_rows in EXPECTED_ROWS.items():
        details = manifest["monthly_results"][month]["released_parquet"]
        path = release_dir / "data" / details["file"]
        rows = pq.ParquetFile(path).metadata.num_rows
        digest = file_sha256(path)
        if rows != expected_rows or rows != details["rows"] or digest != details["sha256"]:
            raise ValueError(f"The row count or checksum of {path.name} disagrees with v1.0.")
        verified[path.name] = {"rows": rows, "sha256": digest}
    for name, details in manifest["reference_files"].items():
        if name not in ("taxi_zones.zip", "taxi_zone_lookup.csv"):
            continue
        digest = file_sha256(release_dir / "reference" / name)
        if digest != details["sha256"]:
            raise ValueError(f"Reference file {name} disagrees with v1.0.")
        verified[name] = {"sha256": digest}
    return verified


def analyze_geography(activity, zone_names, features, study_dates=PROJECT_DATES):
    """Create all RQ2 results from one cohort and one set of aggregations."""
    pickup = summarize_zones(activity, zone_names, "Pickup", study_dates)
    dropoff = summarize_zones(activity, zone_names, "Drop-off", study_dates)
    routes = summarize_routes(activity, zone_names, study_dates)
    all_routes = summarize_routes(activity, zone_names, study_dates, include_same_zone=True)
    morning = summarize_routes(activity, zone_names, study_dates, hours=(8, 9))
    cohort = activity.included_trips
    mapped_pairs = int(all_routes.routes["trips"].sum())

    zones = pickup.zones.rename(columns={"trips": "pickup_trips"}).merge(
        dropoff.zones[["zone_id", "trips"]].rename(columns={"trips": "dropoff_trips"}),
        on="zone_id", validate="one_to_one",
    )
    zones["net_pickups"] = zones["pickup_trips"] - zones["dropoff_trips"]
    zones["pickup_share_of_spatial_cohort"] = zones["pickup_trips"] / cohort
    zones["dropoff_share_of_spatial_cohort"] = zones["dropoff_trips"] / cohort
    coverage = pd.DataFrame([
        {"endpoint": name, "spatial_cohort": cohort,
         "mapped_trips": int(summary.zones["trips"].sum()),
         "unmapped_trips": summary.endpoints_without_geometry,
         "mapped_share": float(summary.zones["trips"].sum() / cohort)}
        for name, summary in (("Pickup", pickup), ("Drop-off", dropoff))
    ])
    matrix = borough_flows(all_routes.routes, zone_names["Borough"].unique())
    monthly_parts = []
    for month in ("2025-05", "2025-06"):
        first = pd.Timestamp(month + "-01")
        bounds = (first.date(), (first + pd.offsets.MonthEnd()).date())
        for endpoint in ("Pickup", "Drop-off"):
            result = summarize_zones(activity, zone_names, endpoint, bounds)
            monthly_parts.append(result.zones.assign(month=month, endpoint=endpoint))

    # One scale across the two maps makes their colors directly comparable.
    maximum = max(int(pickup.zones["trips"].max()), int(dropoff.zones["trips"].max()))
    maps = make_subplots(rows=1, cols=2, specs=[[{"type": "map"}, {"type": "map"}]],
                         subplot_titles=("Pickup zones", "Drop-off zones"), horizontal_spacing=0.04)
    for col, (endpoint, summary) in enumerate((("Pickup", pickup), ("Drop-off", dropoff)), 1):
        trace = zone_map(summary.zones, features, endpoint, color_max=maximum).data[0]
        trace.showscale = col == 2
        maps.add_trace(trace, row=1, col=col)
    map_style = {"style": "white-bg", "center": {"lat": 40.71, "lon": -73.97}, "zoom": 9.05}
    maps.update_layout(map=map_style, map2=map_style, height=600, width=1250,
                       title="Where yellow taxi trips begin and end · May–June 2025",
                       template="plotly_white", margin={"l": 0, "r": 35, "t": 80, "b": 0})

    top_ids = set(pickup.zones.head(10)["zone_id"]) | set(dropoff.zones.head(10)["zone_id"])
    top = zones.loc[zones["zone_id"].isin(top_ids)].copy()
    top["combined"] = top["pickup_trips"] + top["dropoff_trips"]
    top = top.sort_values(["combined", "zone_id"], ascending=[False, True])
    bars = go.Figure()
    for label, column, color in (("Pickups", "pickup_trips", "#187b76"), ("Drop-offs", "dropoff_trips", "#df8b35")):
        bars.add_trace(go.Bar(x=top[column], y=top["Zone"], orientation="h", name=label,
                              marker_color=color, hovertemplate="%{y}<br>%{x:,} trips<extra>%{fullData.name}</extra>"))
    bars.update_layout(template="plotly_white", barmode="group", height=620, width=1250,
                        title="Busiest origin and destination zones · union of both top tens",
                        margin={"l": 230, "r": 30, "t": 65, "b": 40}, legend={"orientation": "h", "y": 1.08})
    bars.update_xaxes(title="Trips", tickformat=",d", rangemode="tozero")
    bars.update_yaxes(autorange="reversed", automargin=True)
    route_figure = ranked_routes(routes.routes)
    route_figure.update_layout(title="Ten busiest directed routes between distinct mapped zones",
                               width=1250, height=560, margin={"l": 430, "r": 30, "t": 70, "b": 50})
    flow_figure = borough_flow_chart(matrix)
    flow_figure.update_layout(title="Borough-to-borough flows · all trips with two mapped endpoints",
                              width=1100, height=650, margin={"l": 130, "r": 70, "t": 70, "b": 100})

    summary = {
        "study_start": str(study_dates[0]), "study_end": str(study_dates[1]),
        "release_rows": activity.source_rows, "missing_pickup_time": activity.missing_pickup_times,
        "pickup_outside_study_period": activity.outside_period,
        "ineligible_spatial_inside_period": activity.ineligible_spatial,
        "spatial_cohort": cohort, "spatial_mask_checked": activity.eligibility_checked,
        "mapped_zones": len(zone_names), "both_endpoints_mapped": mapped_pairs,
        "at_least_one_unmapped_endpoint": all_routes.trips_without_mapped_route,
        "same_zone_trips": mapped_pairs - int(routes.routes["trips"].sum()),
        "distinct_zone_trips": int(routes.routes["trips"].sum()),
        "directed_distinct_zone_pairs": len(routes.routes),
        "pickup_top_10_share_of_mapped": float(pickup.zones.head(10)["trips"].sum() / pickup.zones["trips"].sum()),
        "dropoff_top_10_share_of_mapped": float(dropoff.zones.head(10)["trips"].sum() / dropoff.zones["trips"].sum()),
        "software": {pkg: version(pkg) for pkg in ("pandas", "pyarrow", "geopandas", "plotly", "streamlit", "matplotlib")},
    }
    # Conservation identities catch cohort and join errors before publication.
    assert activity.source_rows == activity.missing_pickup_times + activity.outside_period + activity.ineligible_spatial + cohort
    assert (coverage["mapped_trips"] + coverage["unmapped_trips"]).eq(cohort).all()
    assert mapped_pairs + all_routes.trips_without_mapped_route == cohort
    assert int(matrix.to_numpy().sum()) == mapped_pairs

    tables = {
        "09_zone_totals": zones, "09_endpoint_coverage": coverage,
        "09_directed_routes": routes.routes, "09_morning_routes": morning.routes,
        "09_borough_flows": matrix.rename_axis("pickup_borough").reset_index(),
        "09_monthly_zone_totals": pd.concat(monthly_parts, ignore_index=True),
    }
    figures = dict(zip(FIGURE_NAMES, (maps, bars, route_figure, flow_figure)))
    return GeographicResults(tables, figures, summary)


def markdown_table(frame, columns, limit=10):
    selected = frame.loc[:, columns].head(limit)
    rows = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    for values in selected.itertuples(index=False, name=None):
        rows.append("| " + " | ".join(f"{v:,}" if isinstance(v, int) else str(v) for v in values) + " |")
    return "\n".join(rows)


def report_markdown(result):
    s, t = result.summary, result.tables
    pickups = t["09_zone_totals"].sort_values(["pickup_trips", "zone_id"], ascending=[False, True])
    dropoffs = t["09_zone_totals"].sort_values(["dropoff_trips", "zone_id"], ascending=[False, True])
    p, d = pickups.iloc[0], dropoffs.iloc[0]
    route, morning = t["09_directed_routes"].iloc[0], t["09_morning_routes"].iloc[0]
    coverage = t["09_endpoint_coverage"].set_index("endpoint")
    flows = t["09_borough_flows"].set_index("pickup_borough")
    mapped = s["both_endpoints_mapped"]
    return f"""# RQ2 — Geographic zones, maps and interactive dashboard

**Study:** NYC Yellow Taxi, 1 May–30 June 2025. **Input:** shared dataset v1.0, the same release used by RQ1/RQ3 and RQ4/RQ5.

## Research question and method

Which taxi zones produce the most pickups and drop-offs, and what are the main flows between zones?

The two version-pinned files contain **{s['release_rows']:,} retained trips**. Both files and the reference files were verified against the release manifest using SHA-256; their row counts match the data owner's release. No additional fare, tip, speed or distance thresholds were imposed for geography. Flex Fare and unusual financial values remain represented when the stored spatial eligibility flag permits them.

We use recorded pickup timestamps in New York local time, keep pickups from 1 May through 30 June inclusive, and require `eligible_spatial=True`. The sequential accounting is:

| Step | Trips |
| --- | ---: |
| Shared v1.0 records | {s['release_rows']:,} |
| Excluded: unusable pickup timestamp | {s['missing_pickup_time']:,} |
| Excluded next: pickup outside May–June 2025 | {s['pickup_outside_study_period']:,} |
| Excluded next: spatial eligibility is false or missing | {s['ineligible_spatial_inside_period']:,} |
| **Spatial analysis cohort** | **{s['spatial_cohort']:,}** |

Trips are aggregated in batches by pickup date, pickup hour and the ordered origin–destination zone pair. Both endpoint maps use this same cohort: a drop-off map filtered to 08:00 describes destinations of trips **starting** in that hour, rather than trips ending then. The official polygons are repaired where needed, dissolved to one feature per zone ID, and reprojected to WGS84. The result contains {s['mapped_zones']} distinct mapped zones.

## Map coverage and busiest zones

{coverage.loc['Pickup', 'mapped_trips']:,.0f} pickup endpoints ({coverage.loc['Pickup', 'mapped_share']:.2%}) and {coverage.loc['Drop-off', 'mapped_trips']:,.0f} drop-off endpoints ({coverage.loc['Drop-off', 'mapped_share']:.2%}) match a polygon. The remaining {coverage.loc['Pickup', 'unmapped_trips']:,.0f} pickups and {coverage.loc['Drop-off', 'unmapped_trips']:,.0f} drop-offs are reported separately, never assigned to an arbitrary zone. In particular, lookup IDs such as Unknown (264) and Outside of NYC (265) can pass lookup validation without having a map polygon.

![Pickup and drop-off maps](figures/{FIGURE_NAMES[0]}.png)

*Figure C1. Recorded trips per zone, with one shared color scale for both endpoints. These are raw counts per zone, not counts per unit area or population.*

**{p['Zone']}** has the most pickups ({p['pickup_trips']:,}); **{d['Zone']}** has the most drop-offs ({d['dropoff_trips']:,}). The ten busiest pickup zones account for {s['pickup_top_10_share_of_mapped']:.1%} of mapped pickups; the ten busiest drop-off zones account for {s['dropoff_top_10_share_of_mapped']:.1%} of mapped drop-offs. These separate rankings show where recorded taxi activity is concentrated and whether a zone acts more strongly as an origin or destination.

![Busiest origin and destination zones](figures/{FIGURE_NAMES[1]}.png)

*Figure C2. Union of the ten busiest pickup zones and ten busiest drop-off zones, ordered by their combined endpoint counts. `net_pickups` in the supporting table means pickups minus drop-offs; it does not measure unmet demand or vehicle availability.*

### Top pickup zones

{markdown_table(pickups, ['Zone', 'Borough', 'pickup_trips'])}

### Top drop-off zones

{markdown_table(dropoffs, ['Zone', 'Borough', 'dropoff_trips'])}

## Directed zone-to-zone flows

**{mapped:,} trips** have two mapped endpoints. Of these, {s['same_zone_trips']:,} ({s['same_zone_trips']/mapped:.2%}) begin and end within one taxi zone. The distinct-zone ranking therefore describes **{s['distinct_zone_trips']:,} trips across {s['directed_distinct_zone_pairs']:,} ordered pairs**. Reversing the endpoints creates a different route.

The busiest distinct-zone route is **{route['pickup_zone']} → {route['dropoff_zone']}**, with **{route['trips']:,} trips**. For the illustrative 08:00–09:59 pickup window, the busiest route is **{morning['pickup_zone']} → {morning['dropoff_zone']}** ({morning['trips']:,} trips). This comparison is descriptive: it does not establish a commuting purpose or explain the causes of the pattern.

![Top directed routes](figures/{FIGURE_NAMES[2]}.png)

*Figure C3. The ten busiest directed pairs between distinct mapped zones. {s['at_least_one_unmapped_endpoint']:,} cohort trips have at least one endpoint without geometry and cannot be assigned to a mapped route.*

{markdown_table(t['09_directed_routes'], ['pickup_zone', 'dropoff_zone', 'trips'])}

![Borough flows](figures/{FIGURE_NAMES[3]}.png)

*Figure C4. Pickup borough on rows and drop-off borough on columns. Includes same-zone trips and all {mapped:,} trips with two mapped endpoints; hence its denominator differs from C3. EWR follows the TLC lookup's separate airport-area label.*

Manhattan-to-Manhattan trips number **{int(flows.loc['Manhattan', 'Manhattan']):,}**, or **{flows.loc['Manhattan', 'Manhattan']/mapped:.1%}** of all trips with two mapped endpoints. This is a statement about the observed Yellow Taxi sample and should not be generalized to all travel in NYC.

## Interactive dashboard and reproducibility

Run `python -m streamlit run geography/dashboard.py` from the repository root. The default is the official May–June 2025 release. Main controls select Pickups/Drop-offs, Area and Time of day, with dates, weekday/weekend and Reset view available. Jump links organize Zones & maps, Routes & flows, and Data & downloads. The endpoint map and ten-zone ranking, route map, ten-route ranking and borough heatmap are all displayed. Area selects origins in Pickup view and destinations in Drop-off view; the route section selects the other endpoint independently. Its same-zone option applies to the route map, ranking and heatmap. Full tables, coverage, cohort accounting and CSV downloads remain accessible. Route-map lines connect zone centers rather than reconstructing road paths.

Reproduce the tables, interactive HTML and this report with `python -m geography.project_analysis --html`. Add `--png` to export the four publication figures with Matplotlib; no browser or map token is needed. `geography/geographic_analysis.ipynb` presents the same computations as an executable notebook. All numerical outputs are in `report/tables/09_*.csv` and `report/tables/09_geography_summary.json`. HTML figures use a shared local `plotly.min.js`, so keep that file alongside them for offline viewing.

## Limitations

The analysis covers two months of Yellow Taxi records, not all seasons, all taxi services or all NYC transport. Vendor-reported timestamps and zone IDs can contain errors. Lookup validation does not imply polygon coverage, and route coverage requires both endpoints. Zone counts depend on unequal geographic areas and are not density measures. A zone pair identifies recorded endpoints, not the streets used, travel purpose, causal effects or unmet requests. Daily and hourly filters use trip start time consistently. The weekday/weekend filter describes calendar days; it does not remove public holidays. The separate 2024 demonstration is not used in these findings.

## Sources and contribution

- [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page): May and June 2025 Yellow Taxi records, official lookup and zone boundaries.
- Team release v1.0: `report/TEAM_DATASET_HANDOFF_v1.md` and the downloaded `data/v1/docs/release_manifest_v1.json`.

**Part C contribution:** spatial cohort validation; pickup/drop-off maps and rankings; directed zone and borough flow analysis; geographic dashboard and filters; reproducible notebook, tables, figures and this report section.
"""


def export_results(result, output_root=ROOT, *, png=False, features=None, html=False):
    output_root = Path(output_root)
    tables, figures = output_root / "report/tables", output_root / "report/figures"
    tables.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    for name, frame in result.tables.items():
        frame.to_csv(tables / f"{name}.csv", index=False)
    (tables / "09_geography_summary.json").write_text(json.dumps(result.summary, indent=2) + "\n")
    if html:
        for name, figure in result.figures.items():
            figure.write_html(figures / f"{name}.html", include_plotlyjs="directory", full_html=True)
    if png:
        if features is None:
            raise ValueError("Zone features are required for static map exports.")
        from .static_figures import export_static_figures
        export_static_figures(result, features, figures)
    (output_root / "report/IDAV_geographic_analysis_report.md").write_text(report_markdown(result), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--png", action="store_true", help="Also export report PNGs with Matplotlib.")
    parser.add_argument("--html", action="store_true", help="Also save standalone interactive charts.")
    args = parser.parse_args()
    print("Verifying the shared v1.0 release…", flush=True)
    verification = verify_release()
    names, features = load_zones(ZONE_FILE, LOOKUP_FILE)
    print("Aggregating May–June 2025 trips in batches…", flush=True)
    activity = load_trip_activity(PROJECT_FILES, PROJECT_DATES)
    result = analyze_geography(activity, names, features)
    result.summary["verified_inputs"] = verification
    export_results(result, png=args.png, features=features, html=args.html)
    print(json.dumps({k: v for k, v in result.summary.items() if k not in ("verified_inputs", "software")}, indent=2))
    print("RQ2 tables, figures and report exported.")


if __name__ == "__main__":
    main()
