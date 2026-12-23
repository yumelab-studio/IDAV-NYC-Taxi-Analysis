"""Build local study inputs from pinned TLC files. Never replace a team release."""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
import hashlib

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from data_cleaning import clean_trips, FLAG_DESCRIPTIONS

BASE = "https://d37ci6vzurychx.cloudfront.net/"
DATA = Path(__file__).resolve().parents[1] / "data"
SOURCES = {
    "misc/taxi_zone_lookup.csv": "1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed",
    "misc/taxi_zones.zip": "f6d711917bb4340f8f644d5366c51665489eb2d426dd1a4a55677721ae5adf17",
    "trip-data/yellow_tripdata_2025-05.parquet": "7ef46bcd0fceee7f8c0bb38a532be05bceefabb512d4bb0b32a7727dd862b15c",
    "trip-data/yellow_tripdata_2025-06.parquet": "1bea7f5b09c744414451fa7fef09fbc5a393ffb1621c859be6ba0df23a14e1b6",
}

# Same export schema and normalization as notebook 03.
CORE_SOURCE_FIELDS = [
    'VendorID', 'tpep_pickup_datetime', 'tpep_dropoff_datetime',
    'passenger_count', 'trip_distance', 'RatecodeID', 'store_and_fwd_flag',
    'PULocationID', 'DOLocationID', 'payment_type',
    'fare_amount', 'extra', 'mta_tax', 'tip_amount', 'tolls_amount',
    'improvement_surcharge', 'total_amount', 'congestion_surcharge',
    'Airport_fee', 'cbd_congestion_fee',
]
DERIVED_FIELDS = [
    'pickup_date', 'pickup_hour', 'pickup_weekday', 'is_weekend',
    'duration_minutes', 'speed_mph', 'fare_per_mile_usd', 'payment_label',
]
COHORT_FIELDS = [
    'eligible_core', 'eligible_demand', 'eligible_spatial', 'eligible_motion',
    'eligible_positive_charge', 'eligible_card_cash_fare',
    'eligible_card_tip', 'eligible_fare_per_mile',
]
EXPORT_FIELDS = (
    ['source_month', 'source_row_number'] + CORE_SOURCE_FIELDS +
    DERIVED_FIELDS + list(FLAG_DESCRIPTIONS) + ['zone_lookup_checked'] + COHORT_FIELDS
)
assert len(EXPORT_FIELDS) == len(set(EXPORT_FIELDS)), 'Duplicate output column name.'
INTEGER_COLUMNS = {
    'source_row_number', 'VendorID', 'passenger_count', 'RatecodeID',
    'PULocationID', 'DOLocationID', 'payment_type', 'pickup_hour',
}
TIME_COLUMNS = {'tpep_pickup_datetime', 'tpep_dropoff_datetime', 'pickup_date'}
STRING_COLUMNS = {'source_month', 'store_and_fwd_flag', 'pickup_weekday', 'payment_label'}
BOOL_COLUMNS = set(FLAG_DESCRIPTIONS) | set(COHORT_FIELDS) | {'is_weekend', 'zone_lookup_checked'}
FLOAT_COLUMNS = set(EXPORT_FIELDS) - INTEGER_COLUMNS - TIME_COLUMNS - STRING_COLUMNS - BOOL_COLUMNS
assert len(FLOAT_COLUMNS) + len(INTEGER_COLUMNS) + len(TIME_COLUMNS) + len(STRING_COLUMNS) + len(BOOL_COLUMNS) == len(EXPORT_FIELDS)


def normalize_export(frame: pd.DataFrame) -> pd.DataFrame:
    """Guarantee identical Arrow schemas across batches and months."""
    out = frame.reindex(columns=EXPORT_FIELDS).copy()
    for col in INTEGER_COLUMNS:
        out[col] = pd.to_numeric(out[col], errors='coerce').astype('Int64')
    for col in FLOAT_COLUMNS:
        out[col] = pd.to_numeric(out[col], errors='coerce').astype('float64')
    for col in TIME_COLUMNS:
        out[col] = pd.to_datetime(out[col], errors='coerce').astype('datetime64[ns]')
    for col in STRING_COLUMNS:
        out[col] = out[col].astype('string')
    for col in BOOL_COLUMNS:
        out[col] = out[col].fillna(False).astype(bool)
    return out


def build():
    DATA.mkdir(exist_ok=True)
    target = DATA / "v1"
    if target.exists():
        raise FileExistsError(f"{target} already exists. Use a fresh clone for a separate rebuild.")
    with TemporaryDirectory(dir=DATA) as tmp:
        work = Path(tmp)
        release = work / "release"
        refs = release / "reference"
        refs.mkdir(parents=True)
        (release / "data").mkdir()
        for key, expected in SOURCES.items():
            path = (refs if key.startswith("misc/") else work) / Path(key).name
            print("Downloading", path.name, flush=True)
            urlretrieve(BASE + key, path)
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                raise ValueError(f"Source version changed or download incomplete: {path.name}")
        ids = set(pd.read_csv(refs / "taxi_zone_lookup.csv").LocationID)
        for month, raw, kept in [("2025-05", 4591845, 4527573), ("2025-06", 4322960, 4254377)]:
            source = pq.ParquetFile(work / f"yellow_tripdata_{month}.parquet")
            out = release / "data" / f"yellow_taxi_core_v1_{month}.parquet"
            seen = retained = 0
            writer = None
            try:
                for batch in source.iter_batches(columns=CORE_SOURCE_FIELDS, batch_size=75000):
                    frame = batch.to_pandas()
                    frame["source_month"] = month
                    frame["source_row_number"] = np.arange(seen, seen + len(frame), dtype=np.int64)
                    seen += len(frame)
                    clean = clean_trips(frame, valid_zone_ids=ids).cleaned
                    retained += len(clean)
                    table = pa.Table.from_pandas(normalize_export(clean), preserve_index=False)
                    if writer is None:
                        writer = pq.ParquetWriter(out, table.schema, compression="zstd")
                    writer.write_table(table, row_group_size=75000)
            finally:
                if writer is not None:
                    writer.close()
            if (seen, retained) != (raw, kept) or pq.ParquetFile(out).metadata.num_rows != kept:
                raise ValueError(f"Unexpected counts: {month}, {seen}, {retained}")
            print(month, seen, retained, flush=True)
        (release / "LOCAL_REBUILD.txt").write_text(
            "Local reconstruction from pinned TLC sources. Parquet bytes can differ from Drive v1.\n"
        )
        release.rename(target)


if __name__ == "__main__":
    build()
