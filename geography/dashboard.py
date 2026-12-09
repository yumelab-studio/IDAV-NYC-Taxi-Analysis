"""Run with: python -m streamlit run dashboard.py [-- trips.parquet ...]"""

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
    ranked_zones,
    summarize_zones,
    zone_map,
)


@st.cache_data(show_spinner=False)
def cached_zones(boundaries, lookup):
    return load_zones(boundaries[0], lookup[0])


@st.cache_data(show_spinner="Counting trips by taxi zone…")
def cached_trips(file_versions, date_bounds):
    return load_trip_activity([path for path, _ in file_versions], date_bounds)


def file_version(path):
    return str(path.resolve()), path.stat().st_mtime_ns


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
    with st.sidebar:
        st.header("Filters")
        endpoint = st.radio("Count trips by", ["Pickup", "Drop-off"], horizontal=True)
        boroughs = ["All areas", *sorted(zone_names["Borough"].unique())]
        borough = st.selectbox("Borough or airport area", boroughs)
        date_range = st.date_input(
            "Pickup dates", value=(earliest, latest), min_value=earliest, max_value=latest
        )
        hours = st.slider("Pickup hours", min_value=0, max_value=23, value=(0, 23))
        st.caption("Hours use New York local time. Both endpoints use the trip's pickup time.")

    if len(date_range) != 2:
        st.info("Choose an end date to complete the range.")
        return

    area = None if borough == "All areas" else borough
    summary = summarize_zones(activity, zone_names, endpoint, date_range, hours, area)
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

    st.caption(
        f"Skipped {activity.missing_pickup_times:,} source rows with no usable pickup timestamp. "
        "Data from the NYC Taxi & Limousine Commission."
    )


if __name__ == "__main__":
    main()
