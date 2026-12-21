"""Cohort, geometry-coverage and interactive-filter regression checks.

Run: python -m unittest geography.test_geography -v
"""

from datetime import date
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
from pandas.testing import assert_frame_equal

from .zone_analysis import (
    PROJECT_DATES, borough_flows, load_trip_activity, pickup_times,
    summarize_routes, summarize_zones, zone_map,
)


class GeographyCohortTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.csv = Path(self.temp.name) / "trips.csv"
        self.records = pd.DataFrame({
            "tpep_pickup_datetime": ["2025-05-01 08:00", "2025-05-01 08:59", "2025-05-01 09:00", "2025-05-03 08:00",
                                      "2025-05-01 08:00", "2025-05-01 08:00", "2025-05-01 08:00", "2025-07-01 08:00", None, "2025-05-01 08:00"],
            "PULocationID": [1, 1, 2, 2, 264, 1, 1, 1, 1, 1.5],
            "DOLocationID": [2, 2, 1, 2, 1, 265, 2, 2, 1, 2],
            "eligible_spatial": [True, True, True, True, True, True, False, False, True, True],
        })
        self.records.to_csv(self.csv, index=False)
        self.names = pd.DataFrame({"zone_id": [1, 2, 3], "Borough": ["Manhattan", "Queens", "Brooklyn"], "Zone": ["Zone One", "Zone Two", "Unused"]})
        self.activity = load_trip_activity([self.csv], PROJECT_DATES)

    def test_sequential_cohort_accounting(self):
        a = self.activity
        self.assertEqual((a.source_rows, a.missing_pickup_times, a.outside_period, a.ineligible_spatial, a.included_trips), (10, 1, 1, 1, 7))
        self.assertTrue(a.eligibility_checked)

    def test_endpoint_coverage_and_zero_zones(self):
        pu = summarize_zones(self.activity, self.names, "Pickup", PROJECT_DATES)
        do = summarize_zones(self.activity, self.names, "Drop-off", PROJECT_DATES)
        self.assertEqual((int(pu.zones.trips.sum()), pu.endpoints_without_geometry), (5, 2))
        self.assertEqual((int(do.zones.trips.sum()), do.endpoints_without_geometry), (6, 1))
        self.assertEqual(int(pu.zones.set_index("zone_id").loc[3, "trips"]), 0)

    def test_directed_pairs_same_zone_and_borough_filters(self):
        result = summarize_routes(self.activity, self.names, PROJECT_DATES)
        self.assertEqual(result.routes.trips.tolist(), [2, 1])
        self.assertEqual(result.trips_without_mapped_route, 3)
        all_pairs = summarize_routes(self.activity, self.names, PROJECT_DATES, include_same_zone=True)
        self.assertEqual(int(all_pairs.routes.trips.sum()), 4)
        selected = summarize_routes(self.activity, self.names, PROJECT_DATES, pickup_borough="Manhattan", dropoff_borough="Queens")
        self.assertEqual(int(selected.routes.trips.sum()), 2)
        matrix = borough_flows(all_pairs.routes, self.names.Borough.unique())
        self.assertEqual(int(matrix.to_numpy().sum()), 4)
        self.assertEqual(int(matrix.loc["Brooklyn"].sum()), 0)

    def test_dates_hours_weekends_and_empty_selection(self):
        weekend = summarize_zones(self.activity, self.names, "Pickup", PROJECT_DATES, day_type="Weekend")
        self.assertEqual(int(weekend.zones.trips.sum()), 1)
        nine = summarize_routes(self.activity, self.names, PROJECT_DATES, hours=(9, 9))
        self.assertEqual(nine.routes.trips.tolist(), [1])
        empty = summarize_zones(self.activity, self.names, "Pickup", (date(2025, 5, 4), date(2025, 5, 4)))
        self.assertEqual(int(empty.zones.trips.sum()), 0)
        self.assertEqual(empty.endpoints_without_geometry, 0)

    def test_csv_parquet_equivalence(self):
        parquet = Path(self.temp.name) / "trips.parquet"
        self.records.to_parquet(parquet, index=False)
        other = load_trip_activity([parquet], PROJECT_DATES)
        keys = ["date", "hour", "pickup_zone_id", "dropoff_zone_id"]
        assert_frame_equal(self.activity.route_counts.sort_values(keys).reset_index(drop=True), other.route_counts.sort_values(keys).reset_index(drop=True))

    def test_project_requires_eligibility_and_rejects_duplicate_paths(self):
        raw = Path(self.temp.name) / "raw.csv"
        self.records.drop(columns="eligible_spatial").to_csv(raw, index=False)
        with self.assertRaisesRegex(ValueError, "eligible_spatial"):
            load_trip_activity([raw], PROJECT_DATES)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            load_trip_activity([self.csv, self.csv], PROJECT_DATES)
        demo = load_trip_activity([raw], PROJECT_DATES, require_spatial_eligibility=False)
        self.assertFalse(demo.eligibility_checked)

    def test_timezone_conversion_uses_new_york_clock(self):
        utc = pd.Series(pd.to_datetime(["2025-05-01T02:00:00Z", "2025-05-01T12:00:00Z"]))
        local = pickup_times(utc)
        self.assertEqual(local.dt.hour.tolist(), [22, 8])
        self.assertEqual(local.iloc[0].date(), date(2025, 4, 30))

    def test_borough_map_limits_geometry_and_fits_selected_extent(self):
        features = {"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {"zone_id": zone_id},
             "geometry": {"type": "Polygon", "coordinates": [[
                 [west, 40.70], [west + 0.02, 40.70], [west + 0.02, 40.72],
                 [west, 40.72], [west, 40.70],
             ]]}}
            for zone_id, west in ((1, -74.02), (2, -73.86), (3, -73.98))
        ]}
        selected = summarize_zones(self.activity, self.names, "Pickup", PROJECT_DATES, borough="Queens")
        figure = zone_map(selected.zones, features, "Pickup", fit_to_zones=True)
        self.assertEqual({f["properties"]["zone_id"] for f in figure.data[0].geojson["features"]}, {2})
        self.assertEqual(list(figure.data[0].locations), [2])
        self.assertAlmostEqual(figure.layout.map.center.lon, -73.85)
        self.assertAlmostEqual(figure.layout.map.center.lat, 40.71, places=3)
        self.assertGreater(figure.layout.map.zoom, 10)
        self.assertLess(figure.layout.map.zoom, 14)
        self.assertEqual(figure.data[0].colorbar.orientation, "h")
        self.assertNotIn("bounds", figure.layout.map.to_plotly_json())

    def test_empty_map_selection_keeps_a_valid_view(self):
        selected = self.names.iloc[:0].assign(trips=pd.Series(dtype="int64"))
        figure = zone_map(selected, {"type": "FeatureCollection", "features": []}, "Pickup", fit_to_zones=True)
        self.assertEqual(figure.data[0].geojson["features"], [])
        self.assertEqual(figure.data[0].zmax, 1)
        self.assertEqual(figure.layout.map.zoom, 9.25)

    def test_dashboard_filters_and_empty_states(self):
        from streamlit.testing.v1 import AppTest
        from .zone_analysis import LOOKUP_FILE, ZONE_FILE, load_zones
        frame = self.records.iloc[[0, 1, 2, 3]].copy()
        frame["PULocationID"] = [161, 161, 132, 237]
        frame["DOLocationID"] = [132, 132, 161, 237]
        frame.to_csv(self.csv, index=False)
        if not ZONE_FILE.is_file() or not LOOKUP_FILE.is_file():
            self.skipTest("Download the reference files for the dashboard integration check.")
        script = Path(__file__).with_name("dashboard.py")
        with patch.object(sys, "argv", [str(script), str(self.csv)]):
            app = AppTest.from_file(str(script), default_timeout=30).run()
            self.assertFalse(list(app.exception))
            self.assertEqual(app.metric[0].value, "4")
            self.assertEqual(len(app.get("plotly_chart")), 5)
            self.assertEqual(len(app.tabs), 0)
            self.assertEqual(len(app.dataframe), 4)
            self.assertTrue(any("Route map · 10 busiest connections" in h.value for h in app.subheader))
            self.assertTrue(any("[Routes & flows](#routes)" in m.value for m in app.markdown))
            # Global origin filter and route destination filter must combine.
            app.selectbox(key="zone_borough").set_value("Queens").run()
            self.assertEqual(app.metric[0].value, "1")
            self.assertTrue(any("Where trips start · Queens" in h.value for h in app.subheader))
            connections = app.dataframe[2].value
            self.assertEqual(connections["pickup_zone_id"].tolist(), [132])
            self.assertEqual(connections["dropoff_zone_id"].tolist(), [161])
            chart = json.loads(app.get("plotly_chart")[0].proto.spec)
            names, _ = load_zones()
            expected = set(names.loc[names["Borough"].eq("Queens"), "zone_id"])
            self.assertEqual({f["properties"]["zone_id"] for f in chart["data"][0]["geojson"]["features"]}, expected)
            app.selectbox(key="route_dropoff").set_value("Queens").run()
            self.assertTrue(app.dataframe[2].value.empty)
            app.selectbox(key="route_dropoff").set_value("Manhattan").run()
            self.assertEqual(app.dataframe[2].value["trips"].tolist(), [1])
            # Destination view makes the main Area the destination, retaining an
            # independent origin selector without conflicting area controls.
            app.radio(key="endpoint").set_value("Drop-off").run()
            self.assertEqual(app.metric[0].value, "2")
            self.assertEqual(app.dataframe[2].value["pickup_zone_id"].tolist(), [161])
            self.assertEqual(app.dataframe[2].value["trips"].tolist(), [2])
            app.selectbox(key="route_pickup").set_value("Queens").run()
            self.assertTrue(app.dataframe[2].value.empty)
            app.button(key="reset_view").click().run()
            self.assertEqual(app.metric[0].value, "4")
            self.assertEqual(int(app.dataframe[2].value["trips"].sum()), 3)
            app.checkbox(key="same_zone").check().run()
            self.assertEqual(int(app.dataframe[2].value["trips"].sum()), 4)
            heatmap = json.loads(app.get("plotly_chart")[-1].proto.spec)
            self.assertEqual(heatmap["data"][0]["type"], "heatmap")
            # Time selection, zero results, and restoring all controls.
            app.selectbox(key="day_type").set_value("Weekend").run()
            self.assertEqual(app.metric[0].value, "1")
            app.selectbox(key="time_preset").set_value("Evening").run()
            self.assertEqual(app.metric[0].value, "0")
            self.assertTrue(app.dataframe[2].value.empty)
            app.selectbox(key="time_preset").set_value("Custom hours").run()
            app.slider(key="pickup_hours").set_value((8, 8)).run()
            self.assertEqual(app.metric[0].value, "1")
            app.button(key="reset_view").click().run()
            self.assertEqual(app.metric[0].value, "4")
            self.assertEqual(app.selectbox(key="zone_borough").value, "All areas")
            self.assertEqual(app.selectbox(key="time_preset").value, "All day")
            self.assertEqual(app.selectbox(key="day_type").value, "All days")
            self.assertEqual(app.selectbox(key="route_dropoff").value, "All areas")
            self.assertFalse(app.checkbox(key="same_zone").value)
            self.assertEqual(app.radio(key="endpoint").value, "Pickup")
            self.assertEqual(len(app.slider), 0)
            self.assertEqual(len(app.get("plotly_chart")), 5)
            self.assertFalse(list(app.exception))


if __name__ == "__main__":
    unittest.main()
