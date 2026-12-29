import unittest
from round09 import np, json, DIR, design, N, Schedule, pack, family


class RoundNine(unittest.TestCase):
    def test_design(self):
        rules,parts = design(json.loads((DIR/'manifest.json').read_bytes())['cells'])
        self.assertEqual(len(np.unique(rules.triples,axis=0)),500000)
        self.assertEqual(len(parts),3910)
        self.assertEqual(parts[-1]['trial_stop'],N)
        for p in parts:
            i = p['trial_start']
            self.assertEqual(i%2,0)
            a,b = rules[i:i+2]
            self.assertEqual({**a,'rule':b['rule'],'direction':-1},b)

    def test_agreement(self):
        x = np.array([[1,1,1],[2,2,2],[3,3,2],[4,4,1],[3,3,0],
                      [np.nan,1,1],[2,2,2],[3,3,3],[4,4,4]])
        eligible = np.arange(len(x))!=7
        fn = Schedule()
        for d in (1,-1):
            valid,sig = fn(dict(left=0,middle=1,right=2,direction=d),
                           eligible.astype(int)-1,eligible,None,x)
            np.testing.assert_array_equal(valid,[0,1,1,1,1,0,0,0,1])
            np.testing.assert_array_equal(sig,[0,d,0,0,-d,0,0,0,d])
            self.assertEqual(sig.dtype,np.int8)

    def test_archive(self):
        a = np.arange(395,dtype=float)/395
        for key in ('daily','adjusted','maximum'):
            np.testing.assert_array_equal(family.unpack(pack(**{key:a}))[key],a)
