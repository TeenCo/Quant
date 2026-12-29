import unittest
from dataclasses import replace
import numpy as np
from payoff_network import PayoffNetwork
from screen_context import Bar,Series,context,book_signal,FAMILIES
from screen_risk import Position,Portfolio,Limits,ExitPolicy,Venue
from sequential_screen import Rule,replay
from research_engine import START

T=int(START.timestamp())
V=Venue(1,.001)


def fixture(symbol='BTCUSDT',n=120,step=900,frame='15m'):
    bars=[]
    for i in range(n):
        t=T+i*step
        o=100+i*.2
        bars.append(Bar(t,t+step,o,o+.3,o-.1,o+.2))
    return Series(symbol,frame,bars)


class ForecastTest(unittest.TestCase):
    def test_bins(self):
        net=PayoffNetwork(2)
        x=np.ones(2)
        for y in [-700.,-1.,0.,1.,45.,700.]:
            net.observe(x,y,y<0)
        f=net.predict(x)
        self.assertAlmostEqual(sum(f['probabilities']),1)
        self.assertAlmostEqual(f['p_flat'],(1+1/15)/7)
        self.assertAlmostEqual(f['p_win']+f['p_loss']+f['p_flat'],1)
        self.assertAlmostEqual(f['ev_bps'],45/7)
        self.assertAlmostEqual(f['ev_bps'],f['p_win']*f['win_bps']-f['p_loss']*f['loss_bps'])
        self.assertAlmostEqual(f['rr'],f['win_bps']/f['loss_bps'])
        self.assertTrue(f['q05_bps']<=f['q50_bps']<=f['q95_bps'])
        self.assertGreater(f['uncertainty_bps'],0)
        self.assertAlmostEqual(f['p_adverse'],2.5/7)

    def test_conditional(self):
        net=PayoffNetwork(3)
        x=np.ones(3)
        for _ in range(10):
            net.observe(x,100,False)
            net.observe(-x,-100,True)
        self.assertGreater(net.predict(x)['p_win'],net.predict(-x)['p_win'])
        self.assertLess(net.predict(x)['p_adverse'],net.predict(-x)['p_adverse'])
        self.assertEqual(net.predict(x,True),net.predict(-x,True))


class DataTests(unittest.TestCase):
    def test_quality(self):
        s=fixture()
        rows=s.bars.copy()
        rows[18]=replace(rows[18],complete=False)
        z=Series(s.symbol,s.frame,rows)
        self.assertIsNotNone(context(z,18))
        self.assertIsNone(context(z,20))
        with self.assertRaises(ValueError):
            Series(s.symbol,s.frame,[rows[0],rows[0]])
        with self.assertRaises(ValueError):
            Series(s.symbol,'1m',rows)
        with self.assertRaises(ValueError):
            Series(s.symbol,s.frame,[replace(rows[0],start=T-1)])
        gap=Series(s.symbol,s.frame,rows[:4]+rows[5:])
        self.assertIn('gap',gap.issues[4])
        stale=Series(s.symbol,s.frame,[replace(b,o=100,h=101,l=99,c=100) for b in rows])
        self.assertIsNone(context(stale,30))

    def test_context(self):
        s=fixture()
        h=fixture(step=3600,frame='1h')
        a=context(s,30,h)
        self.assertTrue(a['higher_ready'])
        self.assertEqual(a['regime'],'trending')
        self.assertEqual(a['signals']['momentum'],1)
        self.assertEqual(a['signals']['breakout'],1)
        self.assertEqual(set(a['signals']),set(FAMILIES))
        changed=[replace(b,c=b.l) if b.end>a['clock'] else b for b in h.bars]
        b=context(s,30,Series(h.symbol,h.frame,changed))
        np.testing.assert_array_equal(a['x'],b['x'])
        with self.assertRaises(ValueError):
            context(s,30,s)
        self.assertEqual(context(s,30,peer=fixture('ETHUSDT'))['signals']['relative'],0)

    def test_book(self):
        s=fixture()
        t=s.bars[30].start-1
        book={'BTCUSDT.'+k+'.5':[(t,.7,t),(t+1,-.8,t+1)] for k in ('flow','imbalance')}
        self.assertEqual(context(s,30,book=book)['signals']['microstructure'],1)
        self.assertEqual(book_signal(book,s.symbol,t+65),0)
        with self.assertRaises(ValueError):
            replay({s.symbol:s},[Rule(s.symbol,'microstructure',V)])


class ExitTests(unittest.TestCase):
    def test_both_and_fees(self):
        b=Bar(T,T+900,100,120,80,100)
        for side in (-1,1):
            p=Position('BTCUSDT',side,b,.05,ExitPolicy(),V)
            t=p.step(b,[])
            self.assertEqual(t['reason'],'stop')
            self.assertAlmostEqual(t['entry'],100+.01*side)
            self.assertAlmostEqual(t['exit'],p.initial-.01*side)
            self.assertAlmostEqual(t['fees'],.001*(t['entry']+t['exit']))
            self.assertTrue(t['adverse'])

    def test_trailing_and_gaps(self):
        b=Bar(T,T+900,100,107,99,106)
        p=Position('BTCUSDT',1,b,.05,ExitPolicy(),V)
        self.assertIsNone(p.step(b,[]))
        self.assertGreater(p.stop,100)
        self.assertEqual(p.step(replace(b,o=105,l=100),[])['reason'],'trailing')
        p=Position('BTCUSDT',1,b,.05,ExitPolicy(),V)
        p.step(b,[])
        t=p.step(replace(b,o=90,l=85),['gap'])
        self.assertAlmostEqual(t['exit'],89.99)
        self.assertTrue(t['suspect'])
        self.assertEqual(t['reason'],'gap_stop')

    def test_target_time_spread(self):
        b=Bar(T,T+900,100,101,99,100)
        p=Position('BTCUSDT',1,b,.05,ExitPolicy(bars=1),Venue(0,0,10))
        t=p.step(b,[])
        self.assertAlmostEqual(t['entry'],100.06)
        self.assertAlmostEqual(t['exit'],99.94)
        self.assertEqual(t['reason'],'time')
        p=Position('BTCUSDT',-1,b,.05,ExitPolicy(),V)
        self.assertEqual(p.step(replace(b,l=80),[])['reason'],'target')


class PortfolioTests(unittest.TestCase):
    def test_limits(self):
        data={s:fixture(s) for s in ['BTCUSDT','ETHUSDT']}
        portfolio=Portfolio(Limits())
        for s,z in data.items():
            pos=Position(s,1,z.bars[40],.002,ExitPolicy(),V)
            self.assertEqual(portfolio.allocate(pos,data,{},'capped',100),'entered')
        self.assertLessEqual(sum(p.exposure for p in portfolio.open.values()),3000.01)
        portfolio.balance=8800
        portfolio.update()
        self.assertTrue(portfolio.halted)
        p=Position('AAPL',1,z.bars[40],.002,ExitPolicy(),V)
        self.assertEqual(portfolio.allocate(p,data,{},'fixed',100),'drawdown')

    def test_replay(self):
        s=fixture()
        r=Rule(s.symbol,'momentum',V)
        out=replay({s.symbol:s},[r])
        self.assertGreater(out['summary']['scored'],0)
        self.assertAlmostEqual(sum(t['pnl'] for t in out['trades'])/10000,out['summary']['net'])
        self.assertEqual(out['signals'][0]['neural']['history'],0)
        self.assertGreater(out['signals'][-1]['neural']['history'],30)
        self.assertEqual(sum(out['summary']['decisions'].values()),len(s.bars))
        changed=Series(s.symbol,s.frame,[replace(b,c=b.l) if i>=75 else b for i,b in enumerate(s.bars)])
        later=replay({s.symbol:changed},[r])
        prior=lambda a:[z for z in a['signals'] if z['start']<s.bars[75].start]
        self.assertEqual(prior(out),prior(later))
        reject=replay({s.symbol:s},[replace(r,venue=Venue(5000,1.))])
        self.assertGreater(reject['summary']['decisions']['order_minimum'],0)
        self.assertEqual(reject['summary']['trades'],0)


class CoverageTests(unittest.TestCase):
    def test_reversion_expansion_spread(self):
        a=fixture()
        rows=list(a.bars)
        for i in range(13):
            mid=100+(-1)**i*.2
            if i==12:
                mid=100.45
            rows[i]=replace(rows[i],o=mid,h=mid+.2,l=mid-.2,c=mid)
        s=Series(a.symbol,a.frame,rows)
        ctx=context(s,14,peer=fixture('ETHUSDT'))
        self.assertEqual(ctx['signals']['reversion'],-1)
        self.assertNotEqual(ctx['signals']['relative'],0)
        rows[12]=replace(rows[12],o=100,h=115,l=90,c=110)
        ctx=context(Series(a.symbol,a.frame,rows),14,peer=fixture('ETHUSDT'))
        self.assertEqual(ctx['signals']['expansion'],1)
        self.assertEqual(ctx['signals']['spread'],-1)

    def test_bid_ask(self):
        bar=Bar(T,T+900,1.,1.001,.999,1.,ask=(1.0002,1.0012,.9992,1.0002))
        for side in (-1,1):
            t=Position('EURUSD',side,bar,.01,ExitPolicy(bars=1),V).step(bar,[])
            self.assertAlmostEqual(abs(t['entry']-t['exit']),.00022)
            self.assertLess(t['pnl'],0)

    def test_controls_causal_replay(self):
        s=fixture(n=70)
        for mode in ('neural','frequency','fixed','capped'):
            result=replay({s.symbol:s},[Rule(s.symbol,'momentum',V)],mode=mode)
            self.assertGreater(result['summary']['trades'],0)
            for record in result['signals']:
                self.assertLess(record['cutoff'],record['start'])
                self.assertLessEqual(record['neural']['history'],(record['cutoff']-T)//900)
                self.assertLessEqual(record['notional'],2000.)

    def test_invalid_quality_cannot_cancel_entry(self):
        s=fixture(n=80)
        r=Rule(s.symbol,'momentum',V)
        first=replay({s.symbol:s},[r])['trades'][0]
        rows=list(s.bars)
        idx=(first['start']-T)//900
        rows[idx]=replace(rows[idx],complete=False,missing_close=True)
        other=Series(s.symbol,s.frame,rows)
        result=replay({s.symbol:other},[r])
        self.assertEqual(first['start'],result['trades'][0]['start'])
        self.assertTrue(result['trades'][0]['suspect'])
        self.assertGreater(result['summary']['excluded_labels'][s.symbol],0)

    def test_halt_liquidation(self):
        s=fixture(n=50)
        rows=list(s.bars)
        rows[14]=replace(rows[14],c=rows[14].l)
        z=Series(s.symbol,s.frame,rows)
        limits=Limits(drawdown=1e-8)
        out=replay({s.symbol:z},[Rule(s.symbol,'momentum',V)],limits=limits)
        self.assertTrue(out['summary']['halted'])
        self.assertEqual(len(out['trades']),1)
        self.assertEqual(out['trades'][0]['reason'],'risk_exit')
        self.assertEqual(out['trades'][0]['exit'],rows[15].o-.01)


if __name__=='__main__':
    unittest.main()

