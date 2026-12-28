"""Cross-check the 32 published tables without downloading personal trip records."""
from pathlib import Path
import sys
import unittest
import pandas as pd
import numpy as np
from scipy.stats import ttest_ind

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
sys.path.insert(0, str(ROOT))
from evidence import TABLES, hourly_correlation, omit_pairs, weekly_effect


def read(prefix):
    path, = TABLES.glob(prefix+'*.csv')
    return pd.read_csv(path)


class Evidence(unittest.TestCase):
    def test_inventory(self):
        paths = list(TABLES.glob('*.csv'))
        self.assertEqual(len(paths),32)
        for path in paths:
            with self.subTest(table=path.name):
                t = pd.read_csv(path)
                self.assertFalse(t.empty or t.duplicated().any())
                self.assertFalse(np.isinf(t.select_dtypes('number')).any().any())

    def test_finance(self):
        m = read('05_rq5_monthly')
        np.testing.assert_array_equal(m.original_source_rows-m.structural_exclusions,m.retained_candidate_rows)
        self.assertEqual(m.original_source_rows.sum(),8914805)
        self.assertEqual(m.retained_candidate_rows.sum(),8781950)
        self.assertEqual(m.unique_retained_rows_with_any_review_flag.sum(),1133742)
        self.assertEqual(read('04_median_fares').n.sum(),6018643)
        t = read('04_recorded_card_tip_by')
        self.assertEqual((t.eligible_card_trips.sum(),t.recorded_positive_card_tips.sum()),(5283623,4943107))
        i = read('05_iqr')
        self.assertEqual(i.n_reference_all_months.sum(),read('04_median_fare_per').n.sum())
        h = read('05_rq5_hour')
        self.assertEqual(h.eligible_iqr_rows.sum(),i.n_reference.sum())
        self.assertEqual(i.n_reference.sum(),m.iqr_reference_covered_rows.sum())
        self.assertEqual(h.outlier_1_5_rows.sum(),m.iqr_outlier_1_5_rows.sum())
        self.assertEqual(m.iqr_outlier_3_0_rows.sum(),87258)
        f = read('05_review')
        np.testing.assert_array_equal(f[f.flag=='iqr_outlier_1_5'].flagged_rows,m.iqr_outlier_1_5_rows)

    def test_time(self):
        days = read('07_daily')
        self.assertEqual(len(days),61)
        self.assertEqual(days.trips.sum(),8781929)
        for prefix in ('07_trips_by_hour','07_trips_by_weekday'):
            self.assertEqual(read(prefix).total_trips.sum(),days.trips.sum())
        np.testing.assert_allclose(weekly_effect(days),read('11_full').weekday_minus_weekend)
        welch = read('10_welch')
        np.testing.assert_allclose(welch.bonferroni_p,(7*welch.welch_p).clip(upper=1),atol=1e-12)
        test = ttest_ind(days[days.day_type=='Weekday'].trips,days[days.day_type=='Weekend'].trips,equal_var=False)
        self.assertAlmostEqual(test.pvalue,welch.welch_p.iloc[0])
        np.testing.assert_allclose(test.confidence_interval(),welch.loc[0,['low95','high95']].astype(float))
        h = read('08_hourly')
        self.assertEqual((len(h),h.trips.sum()), (1464,8504206))
        self.assertEqual(h.trips.sum(),read('08_speed').trips.sum())
        np.testing.assert_allclose(hourly_correlation(h),[-.858173,-.474484],atol=1e-6)

    def test_geography(self):
        z = read('09_zone_totals').set_index('zone_id').sort_index()
        self.assertEqual(len(z),263)
        months = read('09_monthly')
        for label,key in [('Pickup','pickup'),('Drop-off','dropoff')]:
            values = z[key+'_trips']
            self.assertEqual(values.sum(),read('09_endpoint').set_index('endpoint').loc[label,'mapped_trips'])
            np.testing.assert_array_equal(values,read('09_zones').sort_values('zone_id')[key+'s'])
            np.testing.assert_array_equal(values,months[months.endpoint==label].groupby('zone_id').trips.sum())
        routes = read('09_directed')
        pd.testing.assert_frame_equal(routes.head(10),read('09_routes'))
        self.assertEqual(routes.trips.sum()+387597,read('09_borough').iloc[:,1:].sum().sum())
        morning = read('09_morning')
        self.assertEqual(morning.trips.sum(),642922)
        self.assertEqual(morning.iloc[0].pickup_zone_id,routes.iloc[0].dropoff_zone_id)
        sensitivity = read('10_pickup')
        self.assertEqual(sensitivity.nlargest(1,'exclude_negative_in_offset_pairs').zone_id.iloc[0],237)

    def test_matching(self):
        data = read('11_matched')
        q = omit_pairs(data)
        self.assertEqual((len(q),q.removed.sum()),(52,73))
        np.testing.assert_allclose(q.usd,6.30)
        np.testing.assert_allclose([q.minutes.min(),q.minutes.max()],[10.7125,10.975],atol=.000001)
        self.assertTrue(omit_pairs(data.head(1)).empty)
        source = read('10_weekday')
        a = source[source.payment_type==1].set_index('pickup_hour')
        self.assertEqual((a.loc[5,'records'],a.loc[11,'records']),(2147,26624))
        self.assertAlmostEqual(a.loc[11,'fare_usd']-a.loc[5,'fare_usd'],4.9)
        self.assertEqual((data.minutes_change.gt(0)&data.fare_change.gt(0)).sum(),73)

    def test_maps(self):
        from geography.portable_map import render_map
        from shapely.geometry import box, mapping
        features = dict(type='FeatureCollection',features=[
            dict(type='Feature',properties=dict(zone_id=i),
                 geometry=mapping(box(-74+i*.01,40.7,-73.99+i*.01,40.71))) for i in (1,2)])
        for options in [dict(zones=pd.DataFrame(dict(zone_id=[1,2],trips=[3,7]))),
                        dict(routes=pd.DataFrame(dict(pickup_zone_id=[1,2],dropoff_zone_id=[2,2],trips=[3,2])))]:
            self.assertTrue(render_map(features,**options).startswith(b'\x89PNG'))


if __name__ == '__main__':
    unittest.main()
