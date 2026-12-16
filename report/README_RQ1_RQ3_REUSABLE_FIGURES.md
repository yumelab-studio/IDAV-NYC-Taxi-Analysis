# RQ1 and RQ3: reusable figures

`src/rq1_rq3_figures.py` has seven functions. Each one reads a small summary table from `report/tables/` and returns a Plotly figure, so the dashboard does not need the large Parquet files.

Install: `pip install pandas plotly`

| Function | Table | Figure |
| --- | --- | --- |
| `plot_trips_by_hour` | `07_trips_by_hour_daytype.csv` | RQ1.1 |
| `plot_weekday_hour_heatmap` | `07_trips_by_weekday_hour.csv` | RQ1.2 |
| `plot_daily_trips` | `07_daily_trips.csv` | RQ1.3 |
| `plot_speed_by_hour` | `08_speed_duration_by_hour.csv` | RQ3.1 |
| `plot_duration_by_hour` | `08_duration_2_to_3_miles_by_hour.csv` | RQ3.2 |
| `plot_zone_speeds` | `08_zone_speed_by_period.csv` | RQ3.3 |
| `plot_trips_vs_speed` | `08_hourly_trips_and_speed.csv` | RQ3.4 |

```python
import streamlit as st
from src.rq1_rq3_figures import plot_speed_by_hour

st.plotly_chart(plot_speed_by_hour('report/tables/08_speed_duration_by_hour.csv'))
```

For the zone map: `08_zone_speed_by_period.csv` has one row per pickup zone with `PULocationID`, so it can be joined to the taxi zone boundaries. It has 67 zones, the ones with at least 1,000 weekday trips both at night and at midday. Night is 00:00-05:59 and midday is 11:00-17:59.

To make the tables again, put the v1.0 dataset in `data/v1/` with the same folders as on the shared Drive, or open the notebooks in Colab with access to that Drive folder, and run notebooks 07 and 08. In Colab, `src/rq1_rq3_figures.py` must be available in a `src` folder next to the notebook.
