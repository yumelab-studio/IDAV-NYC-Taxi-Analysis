"""Compare weekday card rides within directed TLC zone pairs and distance strata."""
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / 'report/tables'
FILES = [ROOT / f'data/v1/data/yellow_taxi_core_v1_2025-{m}.parquet' for m in ('05','06')]
KEYS = ['origin', 'destination', 'lower_miles']


def load_rides(study_only=False):
    """Read selected columns in batches. Never round a distance before filtering."""
    fields = ['tpep_pickup_datetime','eligible_motion','eligible_card_cash_fare','RatecodeID',
              'PULocationID','DOLocationID','payment_type','trip_distance','duration_minutes','fare_amount']
    pieces = []
    for path in FILES:
        for batch in pq.ParquetFile(path).iter_batches(columns=fields, batch_size=150000):
            b = batch.to_pandas()
            dt = b.tpep_pickup_datetime
            keep = (dt.between('2025-05-01','2025-07-01', inclusive='left') &
                    b.eligible_motion & b.eligible_card_cash_fare & b.RatecodeID.eq(1))
            if study_only:
                keep &= (b.payment_type.eq(1) & dt.dt.dayofweek.lt(5) & dt.dt.hour.isin([5,11])
                         & b.trip_distance.between(2,3,inclusive='left'))
            q = b.loc[keep]
            t = q.tpep_pickup_datetime.dt
            pieces.append(pd.DataFrame({
                'hour': t.hour.astype('int8'), 'weekend': t.dayofweek.ge(5),
                'day': (t.normalize() - pd.Timestamp('2025-05-01')).dt.days.astype('int8'),
                'origin': q.PULocationID.fillna(-1).astype('int16'),
                'destination': q.DOLocationID.fillna(-1).astype('int16'),
                'payment': q.payment_type.astype('int8'), 'miles': q.trip_distance,
                'minutes': q.duration_minutes, 'fare': q.fare_amount}))
    return pd.concat(pieces, ignore_index=True)


def select(data, day, payment, low, high, origin=None, destination=None):
    mask = data.miles.between(low,high,inclusive='left')
    for column, value in [('payment',payment),('origin',origin),('destination',destination)]:
        if value is not None:
            mask &= data[column].eq(value)
    if day != 'All days':
        mask &= data.weekend.eq(day == 'Weekend')
    return data.loc[mask]


def match(data, width=.25, minimum=5):
    """Equal weight per shared stratum. Both time windows must meet the size rule."""
    d = data.assign(lower_miles=np.floor(data.miles / width) * width)
    g = d.groupby(KEYS + ['hour']).agg(n=('fare','size'), minutes=('minutes','median'),
                                      fare=('fare','median'), miles=('miles','median'))
    a,b = [g.xs(h, level='hour') for h in (5,11)]
    pairs = a.join(b, how='inner', lsuffix='_05', rsuffix='_11')
    pairs = pairs.loc[(pairs.n_05 >= minimum) & (pairs.n_11 >= minimum)].copy()
    for field in ['minutes','fare','miles']:
        pairs[field+'_change'] = pairs[field+'_11'] - pairs[field+'_05']
    return pairs.reset_index()


def weekly_check():
    """Compare daily totals using complete Mon–Sun weeks as separate blocks."""
    h = pd.read_csv(TABLES/'07_daily_trips.csv', parse_dates=['date'])
    h['week'] = h.date - pd.to_timedelta(h.date.dt.weekday, unit='D')
    d = h[h.groupby('week').date.transform('size').eq(7)]
    weekly = d.groupby(['week','day_type']).trips.mean().unstack()
    weekly['weekday_minus_weekend'] = weekly.Weekday - weekly.Weekend
    weekly.round(2).to_csv(TABLES/'11_full_weeks.csv')


def plot(p):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11,4.8))
    fig.subplots_adjust(left=.09,right=.63,top=.78,bottom=.17)
    ink,teal = '#102B37','#006E70'
    fig.text(.035,.89,'The fare gap persists within pickup and drop-off zones',color=ink,weight='bold',size=19)
    fig.text(.035,.815,'Weekday card trips   /   Standard rate   /   11:00 minus 05:00   /   Each dot is one shared group',color=teal,size=11)
    ax.grid(color='#dbe6e5',zorder=0)
    ax.scatter(p.minutes_change,p.fare_change,s=54,c=teal,edgecolors='white',lw=.7,alpha=.86,zorder=3)
    ax.set(xlim=(0,None),ylim=(0,None),xlabel='Change in median duration (minutes)',ylabel='Change in median fare (USD)')
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6,colors=ink)
    fig.text(.69,.70,'MEDIAN OF GROUP DIFFERENCES',color=teal,weight='bold',size=10)
    fig.text(.69,.57,f'{p.minutes_change.median():+.2f} min',color=ink,weight='bold',size=26)
    fig.text(.69,.46,f'+${p.fare_change.median():.2f}',color=ink,weight='bold',size=26)
    fig.text(.69,.17,'Same direction and 0.25-mile band.\nAt least five records per hour.\nEach group has equal weight.\nStreet routes can still vary.',linespacing=1.55,color=ink,size=11)
    fig.savefig(ROOT/'images/11_matched_routes.png',dpi=150)
    plt.close(fig)


def run():
    weekly_check()
    data = load_rides(True)
    assert data.groupby('hour').size().to_dict() == {5:2147,11:26624}
    zones = pd.read_csv(TABLES / '09_zones.csv').set_index('zone_id').Zone
    d = data[data.origin.isin(zones.index) & data.destination.isin(zones.index)]
    rows = []
    for width, minimum in [(.25,5),(.25,3),(.25,10),(.125,5),(.5,5)]:
        p = match(d,width,minimum)
        rows.append(dict(width=width,minimum=minimum,strata=len(p),
                         routes=len(p[KEYS[:2]].drop_duplicates()),n05=p.n_05.sum(),n11=p.n_11.sum(),
                         delta_minutes=p.minutes_change.median(),delta_fare=p.fare_change.median(),
                         delta_miles=p.miles_change.median(),longer=(p.minutes_change>0).sum(),
                         costlier=(p.fare_change>0).sum()))
        if (width,minimum) == (.25,5):
            p['from_zone'] = p.origin.map(zones)
            p['to_zone'] = p.destination.map(zones)
            plot(p)
            p.round(6).to_csv(TABLES / '11_matched_routes.csv', index=False)
    summary = pd.DataFrame(rows).round(6)
    summary.to_csv(TABLES / '11_matching_checks.csv',index=False)
    print(summary.to_string(index=False))


if __name__ == '__main__':
    run()
