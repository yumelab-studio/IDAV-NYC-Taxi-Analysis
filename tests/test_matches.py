"""Fast checks with no raw data required."""
from pathlib import Path
import sys
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from matched_routes import match, select


class Matching(unittest.TestCase):
    def test_direction_boundaries_and_minimum(self):
        # The reverse direction is scarce at 05. The exact 2.25 boundary
        # must stay in its own stratum. An observation at 3 is out of scope.
        rows = [(1,2,5,2.0)] * 5 + [(1,2,11,2.24)] * 5
        rows += [(1,2,11,2.25)] * 5 + [(2,1,5,2.1)] * 4 + [(2,1,11,2.1)] * 5
        rows += [(1,2,5,3.0)]
        d = pd.DataFrame(rows, columns=['origin','destination','hour','miles'])
        d = d.assign(fare=d.hour+3, minutes=d.hour*2, weekend=False, payment=1)
        q = select(d,'Weekday',1,2,3)
        self.assertEqual(len(q),24)
        self.assertEqual(len(select(q,'Weekday',1,2,3,2,1)),9)
        self.assertTrue(select(q,'Weekend',1,2,3).empty)
        pairs = match(q)
        self.assertEqual(len(pairs),1)
        self.assertEqual(pairs.n_11.iloc[0],5)
        self.assertEqual(pairs.fare_change.iloc[0],6)

    def test_published_groups(self):
        t = ROOT / 'report/tables'
        p = pd.read_csv(t/'11_matched_routes.csv')
        self.assertFalse(p.duplicated(['origin','destination','lower_miles']).any())
        for hour in ['05','11']:
            gap = p['miles_'+hour]-p.lower_miles
            self.assertTrue((gap.ge(0) & gap.lt(.25)).all())
        self.assertEqual((p.n_05.sum(),p.n_11.sum()),(619,1752))
        for key in ['minutes','fare']:
            difference = p[key+'_11']-p[key+'_05']
            self.assertTrue((difference-p[key+'_change']).abs().max()<.000002)
        self.assertEqual(round(p.minutes_change.median(),2),10.82)
        self.assertAlmostEqual(p.fare_change.median(),6.30)
        self.assertEqual(len(pd.read_csv(t/'11_full_weeks.csv')),8)


if __name__ == '__main__':
    unittest.main()
