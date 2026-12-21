"""Reproduce May–June RQ2 from the shared v1 layout, never the 2024 demo."""
from datetime import date
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from zone_analysis import load_zones, load_trip_activity, summarize_routes, summarize_zones, TripActivity

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "v1"
TABLES = ROOT / "report" / "tables"
PERIOD = date(2025, 5, 1), date(2025, 6, 30)
FILES = tuple(DATA / "data" / f"yellow_taxi_core_v1_2025-{m}.parquet" for m in ("05", "06"))
REFS = DATA / "reference" / "taxi_zones.zip", DATA / "reference" / "taxi_zone_lookup.csv"


def load_study():
    for path, rows in zip(FILES, (4527573, 4254377)):
        if pq.ParquetFile(path).metadata.num_rows != rows:
            raise ValueError(f"Unexpected v1 row count in {path.name}")
    names, features = load_zones(*REFS)
    activity = load_trip_activity(FILES, PERIOD)
    if activity.route_counts.trips.sum() != 8781929 or len(names) != 263:
        raise ValueError("Check pickup window, trip inputs and TLC zone polygons.")
    return names, features, activity


def day_filter(activity, group):
    if group == "All days":
        return activity
    def subset(t):
        return t.loc[t.date.dt.dayofweek.ge(5).eq(group == "Weekend")]
    return TripActivity(subset(activity.counts), subset(activity.route_counts),
                        activity.missing_pickup_times)


def export(names, activity):
    zones = names.copy()
    for endpoint, col in [("Pickup", "pickups"), ("Drop-off", "dropoffs")]:
        summary = summarize_zones(activity, names, endpoint, PERIOD)
        counts = summary.zones.set_index("zone_id").trips
        zones[col] = zones.zone_id.map(counts)
        assert counts.sum() + summary.endpoints_without_geometry == 8781929
        print(endpoint, "unmapped", summary.endpoints_without_geometry)
        print(summary.zones.head(3))
    pairs = summarize_routes(activity, names, PERIOD, include_same_zone=True)
    all_routes = pairs.routes
    assert all_routes.trips.sum() + pairs.trips_without_mapped_route == 8781929
    routes = all_routes.loc[all_routes.pickup_zone_id != all_routes.dropoff_zone_id]
    print("Unmapped pairs", pairs.trips_without_mapped_route, "cross-zone records", routes.trips.sum())
    print(routes.head(3).to_string(index=False))
    flows = []
    for airport in ["JFK Airport", "LaGuardia Airport", "Newark Airport"]:
        outbound = routes.pickup_zone.eq(airport) & routes.dropoff_borough.eq("Manhattan")
        inbound = routes.dropoff_zone.eq(airport) & routes.pickup_borough.eq("Manhattan")
        flows.append((airport, routes.loc[outbound, "trips"].sum(), routes.loc[inbound, "trips"].sum()))
    airports = pd.DataFrame(flows, columns=["airport", "to_Manhattan", "from_Manhattan"])
    print(airports)
    for label, table in [("zones", zones), ("routes", routes.head(10)), ("airports", airports)]:
        table.to_csv(TABLES / f"09_{label}.csv", index=False)


if __name__ == "__main__":
    names, _, activity = load_study()
    export(names, activity)
