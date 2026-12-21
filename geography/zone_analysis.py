"""Aggregate TLC trips by taxi zone and build the geographic charts."""

from dataclasses import dataclass
from datetime import date
import json
from math import atan, degrees, log, log2, pi, radians, sin, sinh
from pathlib import Path
import zipfile

import geopandas as gpd
import pandas as pd
import plotly.graph_objects as go
import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[1]
RELEASE_DIR = ROOT / "data" / "v1"
PROJECT_FILES = tuple(RELEASE_DIR / "data" / f"yellow_taxi_core_v1_{month}.parquet" for month in ("2025-05", "2025-06"))
PROJECT_DATES = (date(2025, 5, 1), date(2025, 6, 30))
DATA_DIR = Path(__file__).resolve().parent / "data"
DEMO_FILES = tuple(DATA_DIR / f"yellow_tripdata_2024-{month}.parquet" for month in ("01", "02"))
DEMO_DATES = (date(2024, 1, 1), date(2024, 2, 29))
ZONE_FILE = RELEASE_DIR / "reference" / "taxi_zones.zip"
LOOKUP_FILE = RELEASE_DIR / "reference" / "taxi_zone_lookup.csv"
DAY_TYPES = ("All days", "Weekday", "Weekend")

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
    source_rows: int = 0
    outside_period: int = 0
    ineligible_spatial: int = 0
    eligibility_checked: bool = False

    @property
    def included_trips(self):
        return int(self.route_counts["trips"].sum())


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
    boundary_path = Path(boundaries).resolve()
    source = boundary_path.as_posix()
    if boundary_path.suffix.lower() == ".zip":
        with zipfile.ZipFile(boundary_path) as archive:
            members = [name for name in archive.namelist() if name.lower().endswith(".shp")]
        if len(members) != 1:
            raise ValueError("The boundary ZIP must contain exactly one shapefile.")
        source = f"zip://{source}!{members[0]}"
    zones = gpd.read_file(source, engine="pyogrio").to_crs(4326)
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
    if "eligible_spatial" in by_name:
        selected[by_name["eligible_spatial"]] = "eligible_spatial"

    if suffix == ".parquet":
        batches = (
            batch.to_pandas()
            for batch in parquet.iter_batches(batch_size=BATCH_SIZE, columns=list(selected))
        )
    else:
        batches = pd.read_csv(path, usecols=list(selected), chunksize=BATCH_SIZE)

    try:
        for batch in batches:
            yield batch.rename(columns=selected)
    finally:
        if suffix == ".parquet":
            parquet.close()
        else:
            batches.close()


def pickup_times(values):
    """Treat naïve TLC timestamps as NYC clock time and convert aware inputs to NYC time."""
    times = pd.to_datetime(values, errors="coerce", format="mixed")
    if isinstance(times.dtype, pd.DatetimeTZDtype):
        times = times.dt.tz_convert("America/New_York").dt.tz_localize(None)
    if not pd.api.types.is_datetime64_any_dtype(times.dtype):
        raise ValueError("Pickup timestamps must consistently use NYC local time or one timezone.")
    return times


def spatial_mask(values):
    """Read stored booleans without treating the string 'False' as truthy."""
    normalized = values.astype("string").str.lower().str.strip()
    invalid = values.notna() & ~normalized.isin(["true", "false", "1", "0", "1.0", "0.0"])
    if invalid.any():
        raise ValueError("eligible_spatial contains values other than booleans or 0/1.")
    return normalized.isin(["true", "1", "1.0"])


def load_trip_activity(paths, date_bounds=None, *, require_spatial_eligibility=True):
    """Count eligible OD pairs in batches; keep mutually exclusive exclusion counts.

    Missing time is counted first, then dates outside the study period, then
    spatial ineligibility. Lookup IDs 264/265 can be eligible but have no polygon.
    """
    paths = tuple(Path(path).resolve() for path in paths)
    if not paths or len(set(paths)) != len(paths):
        raise ValueError("Supply at least one trip file, with no duplicate paths.")
    if date_bounds is not None and date_bounds[0] > date_bounds[1]:
        raise ValueError("The start date must be on or before the end date.")
    partial_counts = []
    missing_pickup_times = 0
    source_rows = outside_period = ineligible_spatial = 0
    eligibility_checked = True
    for path in paths:
        file_counts = []
        for batch in trip_batches(path):
            source_rows += len(batch)
            has_eligibility = "eligible_spatial" in batch
            eligibility_checked &= has_eligibility
            if require_spatial_eligibility and not has_eligibility:
                raise ValueError(f"{path.name} has no eligible_spatial flag. Use the cleaned v1 files; --demo is for the 2024 example only.")
            times = pickup_times(batch["pickup_time"])
            missing_pickup_times += int(times.isna().sum())
            days = times.dt.normalize()
            include = times.notna()
            if date_bounds is not None:
                start, end = map(pd.Timestamp, date_bounds)
                in_period = days.between(start, end)
                outside_period += int((include & ~in_period).sum())
                include &= in_period
            if has_eligibility:
                eligible = spatial_mask(batch["eligible_spatial"])
                ineligible_spatial += int((include & ~eligible).sum())
                include &= eligible
            if not include.any():
                continue

            keys = pd.DataFrame({"date": days[include], "hour": times[include].dt.hour.astype("uint8")})
            for endpoint, column in ENDPOINT_COLUMNS.items():
                zone_ids = pd.to_numeric(batch.loc[include, endpoint], errors="coerce")
                valid_ids = zone_ids.between(0, 2**31 - 1) & zone_ids.mod(1).eq(0)
                keys[column] = zone_ids.where(valid_ids, -1).astype("int32")
            file_counts.append(keys.groupby(ROUTE_KEYS, sort=False).size().reset_index(name="trips"))
        if file_counts:
            combined = pd.concat(file_counts, ignore_index=True)
            partial_counts.append(combined.groupby(ROUTE_KEYS, as_index=False, sort=False)["trips"].sum())

    if not partial_counts:
        raise ValueError("No trips with a usable pickup timestamp fall within the input period.")
    route_counts = pd.concat(partial_counts, ignore_index=True)
    route_counts = route_counts.groupby(ROUTE_KEYS, as_index=False, sort=False)["trips"].sum()
    endpoints = []
    for endpoint, column in ENDPOINT_COLUMNS.items():
        counts = route_counts.groupby(["date", "hour", column], as_index=False, sort=False)["trips"].sum()
        endpoints.append(counts.rename(columns={column: "zone_id"}).assign(endpoint=endpoint))
    counts = pd.concat(endpoints, ignore_index=True)[[*GROUP_KEYS, "trips"]]
    return TripActivity(counts, route_counts, missing_pickup_times, source_rows,
                        outside_period, ineligible_spatial, eligibility_checked)


def filter_by_pickup_time(counts, dates, hours, day_type="All days"):
    if day_type not in DAY_TYPES:
        raise ValueError(f"Choose one of {DAY_TYPES}.")
    start, end = map(pd.Timestamp, dates)
    if start > end or not 0 <= hours[0] <= hours[1] <= 23:
        raise ValueError("Invalid date or pickup-hour range.")
    include = counts["date"].between(start, end) & counts["hour"].between(*hours)
    if day_type != "All days":
        weekend = counts["date"].dt.day_of_week.ge(5)
        include &= weekend if day_type == "Weekend" else ~weekend
    return counts.loc[include]


def summarize_zones(activity, zone_names, endpoint, dates, hours=(0, 23), borough=None, day_type="All days"):
    """Filter by trip start, then count each trip once at the selected endpoint."""
    if endpoint not in ENDPOINT_COLUMNS:
        raise ValueError(f"Unknown endpoint: {endpoint}")
    selected = filter_by_pickup_time(activity.counts, dates, hours, day_type)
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
    day_type="All days",
):
    """Rank directed pickup-to-drop-off pairs with two mapped endpoints."""
    selected = filter_by_pickup_time(activity.route_counts, dates, hours, day_type)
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


def fitted_map_view(features):
    """Choose a Mercator camera containing the given zone polygons."""
    if not features["features"]:
        return {"style": "white-bg", "center": {"lat": 40.71, "lon": -73.97}, "zoom": 9.25}
    polygons = gpd.GeoDataFrame.from_features(features, crs=4326)
    west, south, east, north = map(float, polygons.total_bounds)
    longitude_padding = max((east - west) * 0.08, 0.002)
    latitude_padding = max((north - south) * 0.08, 0.002)
    west, east = west - longitude_padding, east + longitude_padding
    south, north = south - latitude_padding, north + latitude_padding
    # MapLibre 'bounds' restricts navigation rather than fitting the polygon.
    # Use a Mercator center/zoom that also contains the area on a narrow chart.
    def mercator_y(latitude):
        sine = sin(radians(latitude))
        return 0.5 - log((1 + sine) / (1 - sine)) / (4 * pi)

    north_y, south_y = mercator_y(north), mercator_y(south)
    zoom = min(log2(240 / (512 * (east - west) / 360)),
               log2(440 / (512 * (south_y - north_y))), 15)
    map_view = {
        "style": "white-bg",
        "center": {"lon": (west + east) / 2,
                   "lat": degrees(atan(sinh(pi * (1 - north_y - south_y))))},
        "zoom": max(0, zoom),
    }
    return map_view


def zone_map(zones, features, endpoint, *, color_max=None, fit_to_zones=False):
    """Draw only the selected zones and optionally fit the map to their extent."""
    zone_ids = set(zones["zone_id"])
    selected_features = {
        "type": "FeatureCollection",
        "features": [feature for feature in features["features"]
                     if feature["properties"]["zone_id"] in zone_ids],
    }
    map_view = fitted_map_view(selected_features) if fit_to_zones else {
        "style": "white-bg", "center": {"lat": 40.71, "lon": -73.97}, "zoom": 9.25,
    }
    maximum = int(zones["trips"].max()) if len(zones) else 0
    figure = go.Figure(
        go.Choroplethmap(
            geojson=selected_features,
            locations=zones["zone_id"],
            featureidkey="properties.zone_id",
            z=zones["trips"],
            zmin=0,
            zmax=max(1, color_max if color_max is not None else maximum),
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
        template="plotly_white",
        map=map_view,
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        height=540,
    )
    if fit_to_zones:
        figure.update_traces(colorbar={"orientation": "h", "x": 0.5, "xanchor": "center",
                                        "y": -0.04, "yanchor": "top", "len": 0.9})
        figure.update_layout(margin={"l": 0, "r": 0, "t": 0, "b": 50})
    return figure


def borough_flows(routes, boroughs=None):
    """Count directed borough pairs, including zero-count combinations."""
    boroughs = sorted(boroughs if boroughs is not None else set(routes["pickup_borough"]) | set(routes["dropoff_borough"]))
    matrix = routes.pivot_table(index="pickup_borough", columns="dropoff_borough", values="trips", aggfunc="sum", fill_value=0)
    return matrix.reindex(index=boroughs, columns=boroughs, fill_value=0).astype("int64")


def borough_flow_chart(matrix):
    figure = go.Figure(go.Heatmap(
        x=list(matrix.columns), y=list(matrix.index), z=matrix.to_numpy(),
        colorscale="Teal", texttemplate="%{z:,.0f}", textfont={"size": 11},
        colorbar={"title": "Trips", "tickformat": ",d"},
        hovertemplate="Pickup: %{y}<br>Drop-off: %{x}<br>%{z:,} trips<extra></extra>",
    ))
    figure.update_layout(template="plotly_white", height=480, margin={"l": 0, "r": 10, "t": 15, "b": 0})
    figure.update_xaxes(title="Drop-off borough or airport area")
    figure.update_yaxes(title="Pickup borough or airport area", autorange="reversed")
    return figure


def route_map(routes, features, top_n=10, *, fit_to_routes=False):
    """Show straight OD connections; these are not reconstructed road paths."""
    polygons = gpd.GeoDataFrame.from_features(features, crs=4326).set_index("zone_id")
    centers = polygons.to_crs(2263).centroid.to_crs(4326)
    figure = go.Figure()
    top = routes.head(top_n)
    maximum = max(1, int(top["trips"].max())) if len(top) else 1
    for row in top.itertuples():
        origin, destination = centers.loc[row.pickup_zone_id], centers.loc[row.dropoff_zone_id]
        label = f"{row.pickup_zone} → {row.dropoff_zone}<br>{row.trips:,} trips"
        figure.add_trace(go.Scattermap(
            lon=[origin.x, destination.x], lat=[origin.y, destination.y],
            mode="lines+markers", line={"width": 1 + 7 * row.trips / maximum, "color": "#187b76"},
            marker={"size": 9, "color": ["#187b76", "#df8b35"]},
            text=[label, label], hovertemplate="%{text}<extra></extra>", showlegend=False,
        ))
    map_view = {"style": "white-bg", "center": {"lat": 40.73, "lon": -73.95}, "zoom": 10}
    if fit_to_routes and len(top):
        endpoint_ids = set(top["pickup_zone_id"]) | set(top["dropoff_zone_id"])
        selected_features = {"type": "FeatureCollection", "features": [
            feature for feature in features["features"] if feature["properties"]["zone_id"] in endpoint_ids
        ]}
        map_view = fitted_map_view(selected_features)
    figure.update_layout(map=map_view, template="plotly_white", height=460,
                         margin={"l": 0, "r": 0, "t": 0, "b": 0})
    # Light zone outlines provide geographic context without external map tiles.
    figure.add_trace(go.Choroplethmap(
        geojson=features, locations=[f["properties"]["zone_id"] for f in features["features"]],
        featureidkey="properties.zone_id", z=[0] * len(features["features"]),
        colorscale=[[0, "rgba(230,236,238,0.25)"], [1, "rgba(230,236,238,0.25)"]],
        marker={"line": {"color": "#b0bfc3", "width": 0.45}}, showscale=False, hoverinfo="skip",
    ))
    figure.data = (figure.data[-1], *figure.data[:-1])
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
    figure.update_layout(template="plotly_white", height=430, margin={"l": 0, "r": 10, "t": 8, "b": 0})
    return figure
