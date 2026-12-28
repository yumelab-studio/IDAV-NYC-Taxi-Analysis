"""Diagnostics that use published tables only. No network or raw trips required."""
from pathlib import Path
import pandas as pd

TABLES = Path(__file__).resolve().parents[1] / 'report' / 'tables'


def omit_pairs(groups):
    """Delete all distance bands of one directed pair at a time."""
    rows = []
    for (origin, destination), block in groups.groupby(['origin', 'destination']):
        keep = groups[~((groups.origin == origin) & (groups.destination == destination))]
        if keep.empty:
            continue
        rows.append(dict(origin=block.iloc[0].from_zone, destination=block.iloc[0].to_zone,
                         removed=len(block), remaining=len(keep),
                         minutes=keep.minutes_change.median(), usd=keep.fare_change.median()))
    return pd.DataFrame(rows, columns=['origin','destination','removed','remaining','minutes','usd'])


def hourly_correlation(hours):
    x = hours[['trips', 'median_speed_mph']]
    means = x.groupby([pd.to_datetime(hours.date).dt.dayofweek, hours.pickup_hour]).transform('mean')
    return x.corr().iloc[0, 1], (x - means).corr().iloc[0, 1]


def weekly_effect(days):
    d = days.copy()
    d['date'] = pd.to_datetime(d.date)
    d['week'] = d.date - pd.to_timedelta(d.date.dt.dayofweek, unit='D')
    full = d[d.groupby('week').date.transform('nunique') == 7]
    means = full.groupby(['week', 'day_type']).trips.mean().unstack()
    return means.Weekday - means.Weekend


if __name__ == '__main__':
    checks = omit_pairs(pd.read_csv(TABLES / '11_matched_routes.csv'))
    print(checks.to_string(index=False))
    print(checks[['minutes', 'usd']].agg(['min', 'max']))
    print('Pooled and centered r', hourly_correlation(pd.read_csv(TABLES / '08_hourly_trips_and_speed.csv')))
    print('Complete weeks', weekly_effect(pd.read_csv(TABLES / '07_daily_trips.csv')))
