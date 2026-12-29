import unittest
from freeze_round07 import catalogue, ledger, shards, np, IDS, OBSERVED
from round07_generator import schedule


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.rules = list(catalogue())

    def test_design(self):
        self.assertEqual(len(set(r['rule'] for r in self.rules)),6718)
        words = [r['word'] for r in self.rules[:4096]]
        self.assertEqual(len(set(words)),4096)
        for a,b in zip(words[::2],words[1::2]):
            self.assertEqual(a^b,2**35-1)
        self.assertEqual([(r['feature'],r['regime'],r['direction']) for r in self.rules[4096:]],
                         [(f,g,d) for f in IDS for g in ('volatile','trending','ranging') for d in (1,-1)])

    def test_mapping(self):
        st = np.array([-1,*OBSERVED])
        for rule in self.rules[:2]:
            valid,act = schedule(rule,st,st>=0,None,None)
            self.assertFalse(valid[0])
            self.assertEqual(act[0],0)
            self.assertEqual(sum(int(v)<<i for i,v in enumerate(act[1:])),rule['word'])

    def test_feature_clock(self):
        st = np.array([0,1,-1,1,1,1,1,1,1])
        reg = np.array([1,1,1,1,2,1,1,1,1])
        x = np.array([1,2,4,3,1,1,np.nan,2,4])[:,None]
        for j,d in enumerate((1,-1)):
            valid,a = schedule(self.rules[4096+j],st,st>=0,reg,x)
            np.testing.assert_array_equal(valid,[0,1,0,1,0,1,0,0,1])
            np.testing.assert_array_equal(a,d*np.array([0,1,0,-1,0,0,0,0,1]))

    def test_ledger(self):
        cells = [(str(i),'s','f') for i in range(23)]
        rows = ledger(cells,self.rules)
        trial = 0
        for sid,p in enumerate(shards(cells,len(self.rules))):
            self.assertEqual(p['shard'],sid)
            self.assertEqual(p['trial_start'],trial)
            for i in range(p['rule_start'],p['rule_stop']):
                r = next(rows)
                self.assertEqual((r['shard'],r['cell'],r['ordinal'],r['trial']),(sid,p['cell'],i,trial))
                self.assertEqual([r[k] for k in ('cash','passive_long','fixed')],list(range(3*trial,3*trial+3)))
                trial += 1
            self.assertEqual(p['trial_stop'],trial)
        self.assertEqual((sid+1,trial),(621,154514))
        self.assertIsNone(next(rows,None))
