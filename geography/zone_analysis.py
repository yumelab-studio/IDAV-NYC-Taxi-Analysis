"""Aggregate TLC trips by taxi zone and build the geographic charts."""

from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import plotly.graph_objects as go
import pyarrow.parquet as pq


DATA_DIR = Path(__file__).resolve().parent / "data"
DEMO_FILES = tuple(DATA_DIR / f"yellow_tripdata_2024-{month}.parquet" for month in ("01", "02"))
DEMO_DATES = (date(2024, 1, 1), date(2024, 2, 29))
ZONE_FILE = DATA_DIR / "taxi_zones.zip"
LOOKUP_FILE = DATA_DIR / "taxi_zone_lookup.csv"

COLUMNS = {
    "pickup_time": ("pickup_datetime", "tpep_pickup_datetime", "lpep_pickup_datetime"),
    "Pickup": ("PULocationID", "pickup_zone_id", "pickup_location_id"),
    "Drop-off": ("DOLocationID", "dropoff_zone_id", "dropoff_location_id"),
}
BATCH_SIZE = 250_000
GROUP_KEYS = ["date", "hour", "endpoint", "zone_id"]
ENDPOINT_COLUMNS = {"Pickup": "pickup_zone_id", "Drop-off": "dropoff_zone_id"}
ROUTE_KEYS = ["date", "hour", *ENDPOINT_COLUMNS.values()]


@dataclass
class TripActivity:
    counts: pd.DataFrame
    route_counts: pd.DataFrame
    missing_pickup_times: int


@dataclass
class ZoneActivity:
    zones: pd.DataFrame
    endpoints_without_geometry: int


@dataclass
class RouteActivity:
    routes: pd.DataFrame
    trips_without_mapped_route: int


def load_zones(boundaries=ZONE_FILE, lookup=LOOKUP_FILE):
    """Return one map feature and one lookup row for each mappable TLC zone."""
    shapefile = f"{Path(boundaries).resolve().as_posix()}!taxi_zones/taxi_zones.shp"
    zones = gpd.read_file(shapefile, engine="pyogrio").to_crs(4326)
    zone_id_column = next(column for column in zones if column.lower() == "locationid")
    zones = zones[[zone_id_column, "geometry"]].rename(columns={zone_id_column: "zone_id"})
    zones["zone_id"] = zones["zone_id"].astype(int)
    zones = zones.loc[zones.geometry.notna() & ~zones.geometry.is_empty].copy()
    # One TLC zone can have several polygon records in the boundary file.
    zones.geometry = zones.geometry.make_valid()
    zones = zones.dissolve(by="zone_id", as_index=False)

    names = pd.read_csv(lookup, usecols=["LocationID", "Borough", "Zone"]).rename(
        columns={"LocationID": "zone_id"}
    )
    mapped_names = zones[["zone_id"]].merge(names, on="zone_id", how="left", validate="one_to_one")
    if mapped_names[["Borough", "Zone"]].isna().any().any():
        raise ValueError("The TLC lookup table is missing a name or borough for a mapped zone.")
    features = json.loads(zones[["zone_id", "geometry"]].to_json(drop_id=True))
    return mapped_names.sort_values("zone_id", ignore_index=True), features


def trip_batches(path):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".parquet":
        parquet = pq.ParquetFile(path)
        columns = parquet.schema_arrow.names
    elif suffix == ".csv":
        columns = pd.read_csv(path, nrows=0).columns
    else:
        raise ValueError(f"{path.name} must be a CSV or Parquet file.")

    by_name = {column.casefold(): column for column in columns}
    selected = {}
    for field, options in COLUMNS.items():
        column = next((by_name[option.casefold()] for option in options if option.casefold() in by_name), None)
        if column is None:
            raise ValueError(f"{path.name} is missing {field}. Expected one of {', '.join(options)}.")
        selected[column] = field

    if suffix == ".parquet":
        batches = (
            batch.to_pandas()
            for batch in parquet.iter_batches(batch_size=BATCH_SIZE, columns=list(selected))
        )
    else:
        batches = pd.read_csv(path, usecols=list(selected), chunksize=BATCH_SIZE)

    for batch in batches:
        yield batch.rename(columns=selected)


def pickup_times(values):
    """Treat naïve TLC timestamps as NYC clock time and convert aware inputs to NYC time."""
    times = pd.to_datetime(values, errors="coerce", format="mixed")
    if isinstance(times.dtype, pd.DatetimeTZDtype):
        times = times.dt.tz_convert("America/New_York").dt.tz_localize(None)
    return times


def load_trip_activity(paths, date_bounds=None):
    """Count zone pairs in batches and derive the endpoint counts from those pairs."""
    partial_counts = []
    missing_pickup_times = 0
    for path in paths:
        for batch in trip_batches(path):
            times = pickup_times(batch["pickup_time"])
            missing_pickup_times += int(times.isna().sum())
            days = times.dt.normalize()
            include = times.notna()
            if date_bounds is not None:
                start, end = map(pd.Timestamp, date_bounds)
                include &= days.between(start, end)
            if not include.any():
                continue

            keys = pd.DataFrame({"date": days[include], "hour": times[include].dt.hour.astype("uint8")})
            for endpoint, column in ENDPOINT_COLUMNS.items():
                zone_ids = pd.to_numeric(batch.loc[include, endpoint], errors="coerce")
                valid_ids = zone_ids.between(0, 2**31 - 1) & zone_ids.mod(1).eq(0)
                keys[column] = zone_ids.where(valid_ids, -1).astype("int32")
            partial_counts.append(keys.groupby(ROUTE_KEYS, sort=False).size().reset_index(name="trips"))

    if not partial_counts:
        raise ValueError("No trips with a usable pickup timestamp fall within the input period.")
    route_counts = pd.concat(partial_counts, ignore_index=True)
    route_counts = route_counts.groupby(ROUTE_KEYS, as_index=False, sort=False)["trips"].sum()
    endpoints = []
    for endpoint, column in ENDPOINT_COLUMNS.items():
        counts = route_counts.groupby(["date", "hour", column], as_index=False, sort=False)["trips"].sum()
        endpoints.append(counts.rename(columns={column: "zone_id"}).assign(endpoint=endpoint))
    counts = pd.concat(endpoints, ignore_index=True)[[*GROUP_KEYS, "trips"]]
    return TripActivity(counts, route_counts, missing_pickup_times)


def filter_by_pickup_time(counts, dates, hours):
    start, end = map(pd.Timestamp, dates)
    return counts.loc[counts["date"].between(start, end) & counts["hour"].between(*hours)]


def summarize_zones(activity, zone_names, endpoint, dates, hours=(0, 23), borough=None):
    """Filter by trip start, then count each trip once at the selected endpoint."""
    selected = filter_by_pickup_time(activity.counts, dates, hours)
    selected = selected.loc[selected["endpoint"].eq(endpoint)]
    totals = selected.groupby("zone_id", as_index=False)["trips"].sum()
    without_geometry = totals.loc[~totals["zone_id"].isin(zone_names["zone_id"]), "trips"].sum()
    zones = zone_names.merge(totals, on="zone_id", how="left", validate="one_to_one")
    zones["trips"] = zones["trips"].fillna(0).astype("int64")
    if borough is not None:
        zones = zones.loc[zones["Borough"].eq(borough)]
    zones = zones.sort_values(["trips", "zone_id"], ascending=[False, True], ignore_index=True)
    return ZoneActivity(zones, int(without_geometry))


def summarize_routes(
    activity,
    zone_names,
    dates,
    hours=(0, 23),
    *,
    pickup_borough=None,
    dropoff_borough=None,
    include_same_zone=False,
):
    """Rank directed pickup-to-drop-off pairs with two mapped endpoints."""
    selected = filter_by_pickup_time(activity.route_counts, dates, hours)
    pairs = list(ENDPOINT_COLUMNS.values())
    routes = selected.groupby(pairs, as_index=False, sort=False)["trips"].sum()
    total = routes["trips"].sum()

    for endpoint in ("pickup", "dropoff"):
        labels = zone_names.rename(
            columns={
                "zone_id": f"{endpoint}_zone_id",
                "Zone": f"{endpoint}_zone",
                "Borough": f"{endpoint}_borough",
            }
        )
        routes = routes.merge(labels, on=f"{endpoint}_zone_id", how="inner", validate="many_to_one")

    unmapped = total - routes["trips"].sum()
    if not include_same_zone:
        routes = routes.loc[routes["pickup_zone_id"].ne(routes["dropoff_zone_id"])]
    if pickup_borough is not None:
        routes = routes.loc[routes["pickup_borough"].eq(pickup_borough)]
    if dropoff_borough is not None:
        routes = routes.loc[routes["dropoff_borough"].eq(dropoff_borough)]
    routes = routes.sort_values(["trips", *pairs], ascending=[False, True, True], ignore_index=True)
    return RouteActivity(routes, int(unmapped))


def zone_map(zones, features, endpoint):
    figure = go.Figure(
        go.Choroplethmap(
            geojson=features,
            locations=zones["zone_id"],
            featureidkey="properties.zone_id",
            z=zones["trips"],
            zmin=0,
            zmax=max(1, int(zones["trips"].max())),
            colorscale=[[0, "#edf1f3"], [0.05, "#c6e5dd"], [0.30, "#479e90"], [1, "#083d51"]],
            marker={"line": {"color": "#526d76", "width": 0.65}},
            colorbar={"title": "Trips", "tickformat": ",d", "thickness": 14},
            customdata=zones[["Zone", "Borough"]],
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>%{customdata[1]}"
                f"<br>%{{z:,}} {endpoint.lower()} trips<extra></extra>"
            ),
        )
    )
    figure.update_layout(
        map={"style": "white-bg", "center": {"lat": 40.71, "lon": -73.97}, "zoom": 9.25},
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        height=540,
    )
    return figure


def ranked_zones(zones):
    top = zones.loc[zones["trips"].gt(0)].head(10)
    labels = top["Zone"].where(
        ~top["Zone"].duplicated(keep=False),
        top["Zone"] + " (zone " + top["zone_id"].astype(str) + ")",
    )
    return ranked_trip_chart(
        top["trips"],
        labels,
        top[["Borough"]],
        "<b>%{y}</b><br>%{customdata[0]}<br>%{x:,} trips<extra></extra>",
    )


def ranked_routes(routes):
    top = routes.head(10)
    labels = top["pickup_zone"] + " → " + top["dropoff_zone"]
    labels = labels.where(
        ~labels.duplicated(keep=False),
        labels + " (" + top["pickup_zone_id"].astype(str)
        + " → " + top["dropoff_zone_id"].astype(str) + ")",
    )
    return ranked_trip_chart(
        top["trips"],
        labels,
        top[["pickup_zone", "pickup_borough", "dropoff_zone", "dropoff_borough"]],
        "<b>Pickup</b> %{customdata[0]} · %{customdata[1]}"
        "<br><b>Drop-off</b> %{customdata[2]} · %{customdata[3]}"
        "<br>%{x:,} trips<extra></extra>",
    )


def ranked_trip_chart(trips, labels, customdata, hovertemplate):
    figure = go.Figure(
        go.Bar(
            x=trips,
            y=labels,
            orientation="h",
            marker_color="#187b76",
            customdata=customdata,
            hovertemplate=hovertemplate,
        )
    )
    figure.update_xaxes(title="Trips", tickformat=",d", rangemode="tozero")
    figure.update_yaxes(autorange="reversed", automargin=True, fixedrange=True)
    figure.update_layout(height=430, margin={"l": 0, "r": 10, "t": 8, "b": 0})
    return figure
