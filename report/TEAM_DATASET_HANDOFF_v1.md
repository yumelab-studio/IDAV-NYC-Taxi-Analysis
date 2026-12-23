# NYC Yellow Taxi | Shared Dataset v1.0

**Course:** Introduction to Data Analysis and Visualization (IDAV), ETF Sarajevo  
**Study period:** May and June 2025, NYC TLC Yellow Taxi  
**Status:** Version-pinned data-preparation release for downstream analysis. A new cleaning policy requires a **new version**. The release does not imply independent approval by all collaborators.

## 1. Where the files live

The two processed Parquet files are **not in the GitHub repository**. Access the shared Google Drive folder:

`My Drive/IDAV_NYC_Taxi_Analysis/shared_data/v1/`

| Relative path in `v1/` | Contents |
| --- | --- |
| `data/yellow_taxi_core_v1_2025-05.parquet` | May cleaned data: 4,527,573 records |
| `data/yellow_taxi_core_v1_2025-06.parquet` | June cleaned data: 4,254,377 records |
| `reference/taxi_zone_lookup.csv` | Official TLC zone IDs, names and boroughs |
| `reference/taxi_zones.zip` | Official TLC zone polygons for maps |
| `docs/release_manifest_v1.json` | Version identity, SHA-256 checksums and provenance |
| `README_DATASET_v1.md` | Dataset-specific documentation |
| `reference/yellow_taxi_data_dictionary.pdf` (optional) | PDF may be absent due to HTTP 403; [official TLC source](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) |

In total, **8,914,805 raw trips** were evaluated, **132,855** structurally excluded and **8,781,950** retained (98.51%). The excluded records had nonpositive trip duration. A suspicious flag is **not automatically a reason to delete a row**; use analysis-specific masks.

## 2. Read the data in Google Colab

Open Colab with an account authorized to view the shared folder. If the folder was shared as a shortcut rather than copied to your My Drive, change the base path accordingly.

```python
from google.colab import drive
drive.mount('/content/drive')
from pathlib import Path
import pyarrow.parquet as pq

root = Path('/content/drive/MyDrive/IDAV_NYC_Taxi_Analysis/shared_data/v1')
files = [
    root / 'data/yellow_taxi_core_v1_2025-05.parquet',
    root / 'data/yellow_taxi_core_v1_2025-06.parquet',
]

for f in files:
    assert f.is_file(), f'Missing file or incorrect Drive mount path: {f}'
    metadata = pq.ParquetFile(f).metadata
    print(f.name, metadata.num_rows)
```

For analysis, prefer reading **selected columns** and **batches** rather than loading both full datasets into RAM:

```python
columns = ['tpep_pickup_datetime', 'PULocationID', 'DOLocationID']
for f in files:
    parquet = pq.ParquetFile(f)
    for batch in parquet.iter_batches(batch_size=100_000, columns=columns):
        chunk = batch.to_pandas()
        # Calculate the required aggregate here.
```

## 3. Recommended analytical fields

| Workstream | Relevant fields / flags |
| --- | --- |
| Demand (RQ1) | `tpep_pickup_datetime`, `pickup_date`, `pickup_hour`, `pickup_weekday`, `is_weekend`, `eligible_demand` |
| Geography (RQ2) | `PULocationID`, `DOLocationID`, `eligible_spatial`, official taxi-zone lookup and boundaries |
| Duration and speed (RQ3) | `duration_minutes`, `speed_mph`, `eligible_motion`; justify plausibility thresholds |
| Fares, tips and payment (RQ4) | `fare_amount`, `tip_amount`, `total_amount`, `payment_type`, `fare_per_mile_usd`; see notebook 04 for eligibility definitions |
| Invalid trips and outliers (RQ5) | `flag_*` variables and notebook 05, including within-subgroup IQR thresholds |

**Interpretation rules:** cash tips are not recorded in TLC's `tip_amount`; do not label absent recorded cash tips as zero cash tips. Keep Flex Fare (`payment_type = 0`) separate from conventional cash/card transactions. Rare high speeds and extreme cost-per-mile values are review flags, not necessarily data errors. Use the correct denominator for each research question.

## 4. Run the study and geography dashboards

Both dashboards use **May–June 2025** by default. For the maps, copy the shared v1 folder into the Git-ignored `data/v1/` directory, preserving the `data/`, `reference/` and `docs/` subfolders. The integrated map uses the same pickup dates as RQ1. From the repository root, install the dependencies and start the [integrated dashboard](../dashboard/app.py) for all five questions.

```bash
python -m pip install -r requirements.txt -r geography/requirements.txt
python -m streamlit run dashboard/app.py
```

For the standalone zone and route explorer, run `python -m streamlit run geography/dashboard.py`. Only the optional `--demo` mode uses the January–February 2024 sample.

Run `python -m geography.project_analysis --png` to verify the original release checksums and monthly row counts, then regenerate the geographic report, tables and figures. The spatial cohort uses actual pickup dates and the stored `eligible_spatial` flag. Map coverage is reported separately.

[Geography guide](../geography/README.md) · [Executed notebook](../geography/geographic_analysis.ipynb) · [RQ2 report](IDAV_geographic_analysis_report.md)

## 5. Reuse financial and outlier figures

Five reusable Plotly functions are in `src/rq4_rq5_figures.py`. They consume the small CSV tables under `report/tables/`, and HTML exports are in `report/figures/`. See `report/README_RQ4_RQ5_REUSABLE_FIGURES.md` for usage. No full-data reread is necessary for those existing figures.

## 6. Reproducibility and change control

- The `docs/release_manifest_v1.json` stored with the Drive data is authoritative for checksums and source lineage.
- Cleaning logic: `src/data_cleaning.py`; notebook sequence: `notebooks/01_...` through `06_shared_dataset_release_and_handoff.ipynb`.
- Historical pre-release review: [DATA_CLEANING_POLICY_FOR_REVIEW.md](archive/DATA_CLEANING_POLICY_FOR_REVIEW.md).
- Keep the raw and processed Parquet files **out of Git**. Never replace a version-pinned v1 file in place; use `v2` and recompute downstream metrics if the cleaning policy changes.
- The [final report](IDAV_NYC_Yellow_Taxi.pdf) and [study notes](STUDY_NOTES.md) cover geography, the dashboard and statistical checks. The [geographic summary](tables/09_geography_summary.json) records map coverage and the inputs used for the detailed RQ2 tables.
