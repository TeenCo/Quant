import unittest
import numpy as np
from behavior_audit import fingerprints, distinct
from exposure_search import occupancy, adjust, TrainingPool
from seed_round_02 import Panel, SYMBOLS, load, templates, folds


class ExposureTests(unittest.TestCase):
    def test_round_trip(self):
        rows = [dict(entry=a, exit=b) for a,b in [(1,2),(0,0),(2,0),(0,3)]]
        self.assertEqual(occupancy(rows), .75)
        for ledger in ([], rows[:-1], rows[-1:], [rows[2]]*2):
            with self.assertRaises(ValueError):
                occupancy(ledger)

    def test_floor_and_gates(self):
        row = dict(profit=.04, score=.4, rejected=[])
        self.assertEqual(adjust(row, .5, -.2)["score"], .04)
        self.assertAlmostEqual(adjust(row, .5, .06)["score"], .01)
        self.assertFalse(adjust(row, .5, .08)["admissible"])
        self.assertFalse(adjust(dict(row,rejected=["score"]), 0., 0.)["admissible"])
        self.assertFalse(row["rejected"])

    def test_behavior(self):
        paths = np.zeros((4, 3, 7))
        paths[:, 0, 0] = 100
        paths[:3, 1, 1] = [99,99,102]
        paths[3, 2, 1] = 99
        paths[0, 1, 6] = 2
        schedule, price = fingerprints(paths)
        self.assertEqual(distinct(schedule)["unique"], 2)
        self.assertEqual(distinct(price)["unique"], 3)

    def test_paired_search_and_cut(self):
        data = {s: load(s, "1d") for s in SYMBOLS}
        _, train, future = next(folds(data[SYMBOLS[0]]))
        specs = list(templates(SYMBOLS[0], "long"))[:32]
        pool = TrainingPool(Panel(data), specs, future[0]["timestamp"])
        self.assertEqual(pool.panel.markets[SYMBOLS[0]], train)
        def ids(guided):
            return [r["uid"] for r in pool.search(52, 23, guided)["trials"]]
        result = ids(True)
        self.assertEqual(result, ids(True))
        self.assertEqual(len(set(result)), 23)
        self.assertEqual(result[:10], ids(False)[:10])
        self.assertTrue(all(r["score"] == r["excess"] for r in pool.search(52)["trials"]))


if __name__ == "__main__":
    unittest.main()
