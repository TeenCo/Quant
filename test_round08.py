import unittest
from collections import Counter
from round08 import schedule, design, np, json, DIR


class TestRound08(unittest.TestCase):
    def test_orders(self):
        x = np.array([[0,0],[1,1],[2,0],[2,1],[0,0],[np.nan,1],[1,2],[2,3]])
        eligible = np.arange(len(x)) != 7
        for d in (1,-1):
            valid, sig = schedule(dict(left=0,right=1,direction=d),
                                  eligible.astype(int)-1,eligible,None,x)
            np.testing.assert_array_equal(valid,[0,1,1,1,1,0,0,0])
            np.testing.assert_array_equal(sig,[0,d,0,0,-d,0,0,0])

    def test_ledger(self):
        rules, parts = design(json.loads((DIR/'manifest.json').read_bytes())['cells'])
        self.assertEqual(Counter(Counter(r['cell'] for r in rules).values()),{4348:21,4346:2})
        for p in parts:
            batch = rules[p['trial_start']:p['trial_stop']]
            self.assertEqual({r['cell'] for r in batch},{p['cell']})
            for a,b in zip(batch[::2],batch[1::2],strict=True):
                self.assertEqual((a['left'],a['right'],a['direction']),
                                 (b['left'],b['right'],-b['direction']))
