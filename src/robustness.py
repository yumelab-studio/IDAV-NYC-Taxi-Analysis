"""Sensitivity checks and a common fare/duration cohort. Run from the repo root."""
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.stats import ttest_ind

ROOT = Path(__file__).resolve().parents[1]
T = ROOT / "report" / "tables"


def run():
    h = pd.read_csv(T / "08_hourly_trips_and_speed.csv", parse_dates=["date"])
    assert len(h) == 1464 and not h.duplicated(["date", "pickup_hour"]).any()
    cols = ["trips", "median_speed_mph"]
    residual = h[cols] - h.groupby([h.date.dt.dayofweek, "pickup_hour"])[cols].transform("mean")
    print("Pearson pooled / after weekday × hour centering:",
          h[cols].corr().iloc[0, 1], residual.corr().iloc[0, 1])
    fields = ["tpep_pickup_datetime", "eligible_motion", "eligible_card_cash_fare",
              "trip_distance", "payment_type", "fare_amount", "duration_minutes",
              "speed_mph", "RatecodeID", "pickup_hour"]
    parts = []
    for m, n in [("05", 4527573), ("06", 4254377)]:
        path = ROOT / "data/v1/data" / f"yellow_taxi_core_v1_2025-{m}.parquet"
        pf = pq.ParquetFile(path)
        assert pf.metadata.num_rows == n
        for batch in pf.iter_batches(columns=fields, batch_size=150000):
            b = batch.to_pandas()
            b["date"] = b.pop("tpep_pickup_datetime").dt.normalize()
            b = b[b.date.between("2025-05-01", "2025-06-30")].copy()
            for field in ["pickup_hour", "payment_type", "RatecodeID"]:
                b[field] = b[field].fillna(-1).astype("int16")
            parts.append(b)
    data = pd.concat(parts, ignore_index=True)
    del parts
    assert len(data) == 8781929
    similar = data.trip_distance.between(2, 3, inclusive="left")
    tests = {}

    def compare(label, series):
        assert len(series) == 61
        weekend = series.index.dayofweek >= 5
        a, b = series[~weekend], series[weekend]
        result = ttest_ind(a, b, equal_var=False)
        tests[label] = (a.mean() - b.mean(), *result.confidence_interval(), result.pvalue)

    for name, lo, hi in [("Daily records", 0, 23), ("Night", 0, 4),
                         ("Morning", 7, 9), ("Evening", 17, 19)]:
        compare(name, data.loc[data.pickup_hour.between(lo, hi)].groupby("date").size())
    day = data.eligible_motion & data.pickup_hour.between(8, 18)
    for name, mask, col in [("Speed", day, "speed_mph"), ("Duration", day, "duration_minutes"),
                            ("Duration [2,3)", day & similar, "duration_minutes")]:
        compare(name, data.loc[mask].groupby("date")[col].median())
    results = pd.DataFrame.from_dict(tests, orient="index", columns=["weekday_minus_weekend", "low95", "high95", "welch_p"])
    results["bonferroni_p"] = (results.welch_p * len(results)).clip(upper=1)
    results.to_csv(T / "10_welch.csv", index_label="measure")
    print(results)
    for side in ["right", "left"]:
        mask = data.eligible_card_cash_fare & data.trip_distance.between(2, 3, inclusive=side)
        print(side, data.loc[mask].groupby("payment_type").fare_amount.agg(["size", "median"]))
    # Identical records for both outcomes. Standard rate only, weekday pickups.
    mask = (similar & data.eligible_motion & data.eligible_card_cash_fare &
            data.RatecodeID.eq(1) & data.date.dt.dayofweek.lt(5))
    matched = data.loc[mask].groupby(["payment_type", "pickup_hour"]).agg(
        records=("fare_amount", "size"), miles=("trip_distance", "median"),
        minutes=("duration_minutes", "median"), fare_usd=("fare_amount", "median"))
    matched.round(4).to_csv(T / "10_weekday_fare_duration.csv")
    print(matched.reset_index().query("pickup_hour in [5,11,18]"))


if __name__ == "__main__":
    run()
