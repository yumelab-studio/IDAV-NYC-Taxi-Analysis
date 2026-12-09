"""Streamlit entry point for the NYC Taxi Zone Explorer."""

from pathlib import Path
import sys

import streamlit as st

from zone_analysis import (
    DEMO_DATES,
    DEMO_FILES,
    LOOKUP_FILE,
    ZONE_FILE,
    load_trip_activity,
    load_zones,
    ranked_routes,
    ranked_zones,
    summarize_routes,
    summarize_zones,
    zone_map,
)


@st.cache_data(show_spinner=False)
def cached_zones(boundaries, lookup):
    return load_zones(boundaries[0], lookup[0])


@st.cache_data(show_spinner="Counting trips by taxi zone and route…")
def cached_trips(file_versions, date_bounds):
    return load_trip_activity([path for path, _ in file_versions], date_bounds)


def file_version(path):
    return str(path.resolve()), path.stat().st_mtime_ns


def show_zone_activity(summary, features, endpoint):
    zones = summary.zones
    mapped_trips, active_zones, unmapped_trips = st.columns(3)
    mapped_trips.metric("Trips in mapped zones", f"{zones['trips'].sum():,}")
    active_zones.metric("Zones with trips", f"{zones['trips'].gt(0).sum():,}")
    unmapped_trips.metric(
        "Trips without a mapped zone",
        f"{summary.endpoints_without_geometry:,}",
        help="Across all areas in the selected time range, including missing or unknown zone IDs.",
    )

    map_column, rank_column = st.columns([3, 2])
    with map_column:
        st.subheader(f"{endpoint} map")
        st.plotly_chart(zone_map(zones, features, endpoint), theme=None, width="stretch")
        st.caption("Color shows trip counts. The scale adjusts as you change filters.")
    with rank_column:
        st.subheader(f"Busiest {endpoint.lower()} zones")
        if zones["trips"].gt(0).any():
            st.plotly_chart(ranked_zones(zones), theme=None, width="stretch")
        else:
            st.info("No mapped trips match these filters.")


def show_routes(activity, zone_names, dates, hours, boroughs):
    st.subheader("Busiest pickup-to-drop-off routes")
    pickup_control, dropoff_control, same_zone_control = st.columns(3)
    pickup = pickup_control.selectbox("Pickup borough or airport area", boroughs)
    dropoff = dropoff_control.selectbox("Drop-off borough or airport area", boroughs)
    include_same_zone = same_zone_control.checkbox("Include trips within one zone")
    summary = summarize_routes(
        activity,
        zone_names,
        dates,
        hours,
        pickup_borough=None if pickup == "All areas" else pickup,
        dropoff_borough=None if dropoff == "All areas" else dropoff,
        include_same_zone=include_same_zone,
    )

    if summary.routes.empty:
        st.info("No mapped routes match these filters.")
    else:
        st.plotly_chart(ranked_routes(summary.routes), theme=None, width="stretch")
        st.caption(
            f"Showing {min(10, len(summary.routes))} of {len(summary.routes):,} matching zone pairs. "
            f"All matching pairs account for {summary.routes['trips'].sum():,} trips."
        )
    st.caption(
        f"Across the selected dates and hours, {summary.trips_without_mapped_route:,} trips "
        "had at least one endpoint outside the mapped zones."
    )


def main():
    st.set_page_config(page_title="NYC Taxi Zone Explorer", page_icon="🚕", layout="wide")
    st.title("NYC Taxi Zone Explorer")

    input_files = tuple(map(Path, sys.argv[1:]))
    demo = not input_files
    files = DEMO_FILES if demo else input_files
    period = DEMO_DATES if demo else None
    if demo:
        st.caption("Demo · Yellow taxi trip records · January and February 2024")
    else:
        st.caption("Trip data · " + ", ".join(path.name for path in files))

    missing = [str(path) for path in (*files, ZONE_FILE, LOOKUP_FILE) if not path.is_file()]
    if missing:
        st.error("Download the required data files using the setup instructions in README.md.")
        st.code("\n".join(missing), language=None)
        return

    try:
        zone_names, features = cached_zones(file_version(ZONE_FILE), file_version(LOOKUP_FILE))
        activity = cached_trips(tuple(map(file_version, files)), period)
    except (ValueError, OSError) as error:
        st.error(str(error))
        return

    dates = activity.counts["date"]
    earliest, latest = period or (dates.min().date(), dates.max().date())
    boroughs = ["All areas", *sorted(zone_names["Borough"].unique())]
    with st.sidebar:
        st.header("Time filters")
        date_range = st.date_input(
            "Pickup dates", value=(earliest, latest), min_value=earliest, max_value=latest
        )
        hours = st.slider("Pickup hours", min_value=0, max_value=23, value=(0, 23))
        st.caption("Maps and routes use the trip's pickup time in New York.")
        st.header("Zone map filters")
        endpoint = st.radio("Count trips by", ["Pickup", "Drop-off"], horizontal=True)
        borough = st.selectbox("Borough or airport area", boroughs)

    if len(date_range) != 2:
        st.info("Choose an end date to complete the range.")
        return

    map_tab, routes_tab = st.tabs(["Zone activity", "Zone-to-zone routes"])
    with map_tab:
        area = None if borough == "All areas" else borough
        summary = summarize_zones(activity, zone_names, endpoint, date_range, hours, area)
        show_zone_activity(summary, features, endpoint)
    with routes_tab:
        show_routes(activity, zone_names, date_range, hours, boroughs)

    st.caption(
        f"Skipped {activity.missing_pickup_times:,} source rows with no usable pickup timestamp. "
        "Data from the NYC Taxi & Limousine Commission."
    )


if __name__ == "__main__":
    main()
