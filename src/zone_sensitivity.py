"""Test how the leading pickup zone depends on repeated records."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEY = ["VendorID", "tpep_pickup_datetime", "tpep_dropoff_datetime",
       "PULocationID", "DOLocationID", "trip_distance"]


def run():
    parts = [pd.read_parquet(ROOT / f"data/v1/data/yellow_taxi_core_v1_2025-{m}.parquet",
                             columns=KEY + ["fare_amount"]) for m in ("05", "06")]
    all_rows = pd.concat(parts, ignore_index=True)
    del parts
    rows = all_rows.loc[all_rows.tpep_pickup_datetime.between("2025-05-01", "2025-07-01", inclusive="left")]
    del all_rows
    assert len(rows) == 8781929
    paired = rows.loc[rows.duplicated(KEY, keep=False)]
    groups = paired.groupby(KEY, dropna=False).fare_amount
    assert groups.size().max() == 2
    print("Repeated keys", len(groups), "with cancelling fares", groups.sum().abs().lt(.01).sum())
    flip = (groups.transform("sum").abs().lt(.01) & paired.fare_amount.lt(0)
            & groups.transform("max").gt(0))
    print("Opposite-sign reversals screened", flip.sum())
    zones = pd.read_csv(ROOT / "report/tables/09_zones.csv").set_index("zone_id")
    assert zones.pickups.equals(rows.PULocationID.value_counts().reindex(zones.index, fill_value=0).astype("int64"))
    for name, drop in [("one_per_key", rows.index[rows.duplicated(KEY)]),
                       ("exclude_negative_in_offset_pairs", paired.index[flip])]:
        removed = rows.loc[drop, "PULocationID"].value_counts()
        zones[name] = zones.pickups - removed.reindex(zones.index, fill_value=0)
    top = zones.nlargest(10, "pickups").drop(columns="dropoffs")
    print(top.to_string())
    for field in ["one_per_key", "exclude_negative_in_offset_pairs"]:
        assert zones[field].idxmax() in top.index
    top.to_csv(ROOT / "report/tables/10_pickup_sensitivity.csv")


if __name__ == "__main__":
    run()
