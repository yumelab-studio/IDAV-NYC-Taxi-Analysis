"""Run with: python -m streamlit run geography/dashboard.py."""

import argparse
from pathlib import Path
import sys

import pandas as pd
import streamlit as st

# Streamlit runs this as a script; share the package used by the notebook.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from geography.night_theme import night_chart
from geography.zone_analysis import (
    DAY_TYPES, DEMO_DATES, DEMO_FILES, LOOKUP_FILE, PROJECT_DATES, PROJECT_FILES,
    ZONE_FILE, borough_flow_chart, borough_flows, filter_by_pickup_time,
    load_trip_activity, load_zones, ranked_routes, ranked_zones, route_map,
    summarize_routes, summarize_zones, zone_map,
)


@st.cache_data(show_spinner=False)
def cached_zones(boundaries, lookup):
    return load_zones(boundaries[0], lookup[0])


@st.cache_data(show_spinner="Preparing zone and route counts…")
def cached_trips(file_versions, date_bounds, require_spatial):
    return load_trip_activity([item[0] for item in file_versions], date_bounds,
                              require_spatial_eligibility=require_spatial)


def file_version(path):
    path = Path(path)
    stat = path.stat()
    return str(path.resolve()), stat.st_mtime_ns, stat.st_size


def parse_inputs(argv=None):
    parser = argparse.ArgumentParser(description="NYC Taxi Zone Explorer")
    parser.add_argument("trips", nargs="*", type=Path, help="Optional cleaned CSV or Parquet files.")
    parser.add_argument("--demo", action="store_true", help="Use the separate January–February 2024 example.")
    parser.add_argument("--boundaries", type=Path, default=ZONE_FILE)
    parser.add_argument("--lookup", type=Path, default=LOOKUP_FILE)
    args = parser.parse_args(argv)
    if args.demo and args.trips:
        parser.error("Use either --demo or explicit trip paths.")
    return args


TIME_PRESETS = {
    "All day": (0, 23), "Morning": (8, 9), "Evening": (17, 20),
}


def reset_view(earliest, latest):
    for key, value in {
        "endpoint": "Pickup", "zone_borough": "All areas", "time_preset": "All day",
        "pickup_dates": (earliest, latest), "pickup_hours": (0, 23),
        "day_type": "All days", "route_pickup": "All areas", "route_dropoff": "All areas",
        "same_zone": False,
    }.items():
        st.session_state[key] = value


def section_navigation():
    st.markdown("[↑ Filters](#explorer) · [Zones & maps](#zones) · [Routes & flows](#routes) · [Data & downloads](#data)")


def show_places(summary, features, endpoint, area):
    st.header("Zones & maps", anchor="zones")
    title = "Where trips start" if endpoint == "Pickup" else "Where trips end"
    st.subheader(f"{title} · {area or 'All areas'}")
    mapped, active = st.columns(2)
    mapped.metric("Mapped trips in selected area", f"{summary.zones['trips'].sum():,}")
    active.metric("Active zones", f"{summary.zones['trips'].gt(0).sum():,}")
    if summary.zones["trips"].gt(0).any():
        if st.toggle("Use a static zones map (no WebGL)", key="static_zones"):
            from geography.portable_map import render_map
            st.image(render_map(features, zones=summary.zones), width="stretch")
            st.caption("Colors rescale with the filters. Exact values appear in Data & downloads.")
        else:
            night_chart(zone_map(summary.zones, features, endpoint, fit_to_zones=True),
                            theme=None, width="stretch", key=f"zone_map:{endpoint}:{area or 'all'}")
            st.caption("Brighter zones have more recorded trips. Hover for exact counts. Colors rescale for the selected view.")
        st.subheader("10 busiest zones")
        night_chart(ranked_zones(summary.zones), theme=None, width="stretch", key="zone_ranking")
    else:
        st.info("No mapped trips match these choices. Try another area or use Reset view.")
    section_navigation()


def show_routes(activity, names, features, dates, hours, day_type, endpoint, area):
    st.header("Routes & flows", anchor="routes")
    st.write("Explore directed connections between taxi zones and the larger flows between boroughs.")
    areas = ["All areas", *sorted(names["Borough"].unique())]
    other_control, same_control = st.columns(2, vertical_alignment="bottom")
    if endpoint == "Pickup":
        other = other_control.selectbox("Destination area", areas, key="route_dropoff")
        pickup_area, dropoff_area = area, None if other == "All areas" else other
    else:
        other = other_control.selectbox("Origin area", areas, key="route_pickup")
        pickup_area, dropoff_area = None if other == "All areas" else other, area
    include_same_zone = same_control.checkbox("Include trips within one zone", key="same_zone")
    st.caption(f"From: {pickup_area or 'All areas'} → To: {dropoff_area or 'All areas'}. The main Area choice selects origins for Pickups and destinations for Drop-offs.")
    summary = summarize_routes(activity, names, dates, hours, day_type=day_type,
        pickup_borough=pickup_area, dropoff_borough=dropoff_area, include_same_zone=include_same_zone)
    trips, pairs = st.columns(2)
    trips.metric("Trips in matching mapped connections", f"{summary.routes['trips'].sum():,}")
    pairs.metric("Directed zone pairs", f"{len(summary.routes):,}")
    if summary.routes.empty:
        st.info("No mapped connections match these choices.")
    else:
        st.subheader("Route map · 10 busiest connections")
        if st.toggle("Use a static routes map (no WebGL)", key="static_routes"):
            from geography.portable_map import render_map
            st.image(render_map(features, routes=summary.routes), width="stretch")
            st.caption("Blue dots mark origins. Arrows show direction between zone centers. Rings mark same-zone trips.")
        else:
            night_chart(route_map(summary.routes, features, top_n=10, fit_to_routes=True),
                            theme=None, width="stretch",
                            key=f"route_map:{endpoint}:{pickup_area}:{dropoff_area}:{include_same_zone}")
            st.caption("Blue marks the origin and yellow marks the destination. Lines connect zone centers, not the actual roads taken. Reverse directions count separately.")
        st.subheader("10 busiest directed connections")
        ranking = ranked_routes(summary.routes)
        top = summary.routes.head(10)
        ranking.data[0].y = top["pickup_zone"] + "<br>→ " + top["dropoff_zone"]
        ranking.update_layout(height=620)
        ranking.update_yaxes(tickfont={"size": 11})
        night_chart(ranking, theme=None, width="stretch", key="route_ranking")
    st.subheader("Borough-to-borough flows")
    matrix = borough_flows(summary.routes, names["Borough"].unique())
    night_chart(borough_flow_chart(matrix), theme=None, width="stretch", key="borough_flows")
    included = "included" if include_same_zone else "excluded"
    st.caption(f"Rows are pickup areas; columns are drop-off areas. Trips within the same taxi zone are {included}. This heatmap follows the route choices above.")
    st.caption(f"Before area and same-zone filters, {summary.trips_without_mapped_route:,} trips in this time window lack at least one mapped endpoint.")
    section_navigation()
    return summary


def show_data(activity, names, zones, routes, dates, hours, day_type, endpoint, time_total, files):
    st.header("Data & downloads", anchor="data")
    st.subheader("Map coverage")
    coverage_rows = []
    for label in ("Pickup", "Drop-off"):
        result = summarize_zones(activity, names, label, dates, hours, day_type=day_type)
        mapped = int(result.zones["trips"].sum())
        coverage_rows.append({"Endpoint": label, "Mapped trips": mapped,
            "Unmapped trips": result.endpoints_without_geometry,
            "Coverage": f"{mapped/time_total:.2%}" if time_total else "—"})
    st.dataframe(pd.DataFrame(coverage_rows), hide_index=True, width="stretch")
    st.caption("Coverage uses all areas in the current time window. Unknown locations cannot be assigned to a borough. Route coverage requires both endpoints.")
    st.subheader("All matching zone counts")
    st.caption(f"{endpoint} counts follow the main Area and time choices.")
    st.dataframe(zones.zones, hide_index=True, width="stretch")
    st.download_button("Download zone counts", zones.zones.to_csv(index=False),
                       file_name="taxi_zone_counts.csv", mime="text/csv", key="zone_download")
    st.subheader("All matching directed connections")
    st.dataframe(routes.routes, hide_index=True, width="stretch")
    st.download_button("Download connections", routes.routes.to_csv(index=False),
                       file_name="taxi_directed_routes.csv", mime="text/csv", key="route_download")
    st.subheader("How the analysis cohort was prepared")
    st.dataframe(pd.DataFrame({
        "Step": ["Cleaned input records", "Excluded: unusable pickup timestamp", "Excluded next: pickup outside study period", "Excluded next: spatial ineligibility", "Spatial cohort before interactive filters"],
        "Trips": [activity.source_rows, activity.missing_pickup_times, activity.outside_period,
                  activity.ineligible_spatial, activity.included_trips],
    }), hide_index=True, width="stretch")
    st.write("The shared v1.0 spatial eligibility flag is applied. Fare, tip and speed anomalies are not extra geography exclusions. Lookup IDs such as Unknown (264) and Outside of NYC (265) can be valid entries without having a polygon.")
    st.write("All time choices use trip start in New York, including when viewing destinations. Weekdays are Monday–Friday and include public holidays. These are recorded Yellow Taxi trips per zone for two months; zone sizes differ, and counts do not measure unmet requests or all NYC transport.")
    st.caption("Input files: " + ", ".join(path.name for path in files))
    st.markdown("[NYC Taxi & Limousine Commission data and zone definitions](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)")
    section_navigation()


def main():
    st.set_page_config(page_title="NYC Taxi Explorer", page_icon="🚕", layout="wide")
    args = parse_inputs()
    files = tuple(args.trips) or (DEMO_FILES if args.demo else PROJECT_FILES)
    period = None if args.trips else (DEMO_DATES if args.demo else PROJECT_DATES)
    st.title("NYC Taxi Explorer", anchor="explorer")
    st.write("One set of choices, with clear sections for zones, routes and the supporting data.")
    if args.demo:
        st.warning("January–February 2024 demonstration, outside the project's May–June 2025 study period.")
    elif not args.trips:
        st.caption("IDAV · Part C · Yellow Taxi · May–June 2025")
    missing = [str(path) for path in (*files, args.boundaries, args.lookup) if not path.is_file()]
    if missing:
        st.error("Required files are missing. Follow geography/README.md to copy the shared v1.0 release into data/v1/.")
        st.code("\n".join(missing), language=None)
        return
    try:
        names, features = cached_zones(file_version(args.boundaries), file_version(args.lookup))
        activity = cached_trips(tuple(map(file_version, files)), period, not args.demo)
    except (ValueError, OSError, RuntimeError) as error:
        st.error(str(error))
        return
    dates = activity.counts["date"]
    earliest, latest = period or (dates.min().date(), dates.max().date())
    controls = st.columns([1.3, 1.3, 1.1, 0.7], vertical_alignment="bottom")
    with controls[0]:
        endpoint = st.radio("Show", ["Pickup", "Drop-off"], horizontal=True, key="endpoint",
                            format_func=lambda value: {"Pickup": "Pickups", "Drop-off": "Drop-offs"}[value])
    with controls[1]:
        borough = st.selectbox("Area", ["All areas", *sorted(names["Borough"].unique())], key="zone_borough")
    with controls[2]:
        preset = st.selectbox("Time of day", [*TIME_PRESETS, "Custom hours"], key="time_preset")
    with controls[3]:
        st.button("Reset view", key="reset_view", on_click=reset_view, args=(earliest, latest))
    hours = TIME_PRESETS.get(preset)
    if hours is None:
        hours = st.slider("Pickup hours", 0, 23, (0, 23), key="pickup_hours")
    with st.expander("Dates & weekdays"):
        date_range = st.date_input("Pickup dates", value=(earliest, latest), min_value=earliest, max_value=latest, key="pickup_dates")
        day_type = st.selectbox("Day type", DAY_TYPES, key="day_type")
    if len(date_range) != 2:
        st.info("Choose both dates to complete the range, or use Reset view.")
        return
    area = None if borough == "All areas" else borough
    window = filter_by_pickup_time(activity.route_counts, date_range, hours, day_type)
    time_total = int(window["trips"].sum())
    zones = summarize_zones(activity, names, endpoint, date_range, hours, area, day_type)
    selected = int(zones.zones["trips"].sum()) if area else time_total
    st.metric("Trips matching your main choices", f"{selected:,}")
    st.caption(f"{date_range[0]:%d %b %Y} – {date_range[1]:%d %b %Y} · {hours[0]:02d}:00–{hours[1]:02d}:59 · {day_type.lower()} · New York start time")
    section_navigation()
    show_places(zones, features, endpoint, area)
    routes = show_routes(activity, names, features, date_range, hours, day_type, endpoint, area)
    show_data(activity, names, zones, routes, date_range, hours, day_type, endpoint, time_total, files)


if __name__ == "__main__":
    main()
