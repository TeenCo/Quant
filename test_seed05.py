import unittest
from seed05_features import np,build,size
from seed05 import components,verify,ROOT


class SeedFiveTests(unittest.TestCase):
    def setUp(self):
        self.b=np.load(ROOT/'BTCUSDT_1d.npy')[:110].copy()

    def test_future(self):
        before=build('BTCUSDT','1d',self.b)
        self.b[69:,2:6]*=1.03
        self.b[69:,5]=self.b[69:,4]
        after=build('BTCUSDT','1d',self.b)
        for k in ('votes','state','risk','notional','p','base'):
            np.testing.assert_array_equal(before[k][:63],after[k][:63])

    def test_risk(self):
        p=np.array([[.2,.7,.1],[.2,.7,.1]])
        v=size(p,np.array([.001,.10]),52)
        self.assertTrue((v[:,0]<v[:,1]).all() and (v[1]<v[0]).all())
        self.assertTrue((v[1]<=250).all() and (v<=2000).all())
        self.assertTrue((size(p,np.zeros(2),525600)<=500000/525600).all())

    def test_vote_encoding_and_tick(self):
        from seed05_features import library
        from seed05 import OFF
        d=build('BTCUSDT','1d',self.b)
        r,_,_=components(d)
        for ids in [OFF,OFF+99,OFF+[249,249,249,99]]:
            a=library()[ids][d['state']]
            mask=((np.take_along_axis(d['votes'],abs(a)-1,axis=1)==(a>0)).sum(1)>=2)&d['ok']
            for s,sign in enumerate([1,-1]):
                o=self.b[8:,2]+sign*.01
                c=self.b[8:,5]-sign*.01
                pnl=d['notional'][:,s]*(sign*(c-o)-.001*(c+o))/o
                self.assertEqual(r[s,ids,4].sum(),np.rint(pnl[mask]*1e6).sum())

    def test_direct_counts(self):
        r=np.fromfile(ROOT/'BTCUSDT_1d_long.parts',dtype='<i8').reshape(850,7)
        z=np.fromfile(ROOT/'BTCUSDT_1d_long.counts',dtype='<u4').reshape(-1,4)
        verify(r,z)


if __name__=='__main__':
    unittest.main()
