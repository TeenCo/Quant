import unittest
from timeframes import aggregate, checked, bounds, DAY


class BarTests(unittest.TestCase):
    def test_ohlcv(self):
        rows = [(i*60,10+i,11+i,8+i,9+i,3) for i in range(6)]
        self.assertEqual(list(aggregate(rows,60,"5m")),[(0,300,10,15,8,13,15)])
        self.assertFalse(list(aggregate(rows[1:],60,"5m")))
        self.assertFalse(list(aggregate(rows[:2]+rows[3:],60,"5m")))

    def test_bad_rows(self):
        valid = (0,10,11,8,9,3)
        for rows in [[valid,valid],[(0,10,11,0,9,3)],[(1,10,11,8,9,3)]]:
            with self.assertRaises(ValueError):
                list(checked(rows,60))

    def test_monday(self):
        self.assertEqual(bounds(5*DAY,"1w"),(4*DAY,11*DAY))
