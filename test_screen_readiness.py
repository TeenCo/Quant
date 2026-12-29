"""Regression cases for checked feeds and venue-specific order constraints."""
import unittest
from datetime import datetime,timezone
from screen_context import load_series,Series
from screen_risk import screening_venue,Portfolio,Limits,Position,ExitPolicy
from test_sequential_screen import fixture


class Readiness(unittest.TestCase):
    def test_change_boundary(self):
        switch=int(datetime(2021,8,26,6,tzinfo=timezone.utc).timestamp())
        for sym,qty,px in [('BTCUSDT',.000251,50000),('ETHUSDT',.00401,3000)]:
            v=screening_venue(sym)
            self.assertTrue(v.allowed(qty,px,switch-1))
            self.assertFalse(v.allowed(qty,px,switch))
            self.assertTrue(v.allowed(.01,px,switch))
            self.assertFalse(v.allowed(.01,990,switch))

    def test_broker_profiles(self):
        for sym,units,px in [('AAPL',1,120),('EURUSD',1000,1.20)]:
            v=screening_venue(sym)
            self.assertFalse(v.allowed(units/2,px,0))
            self.assertTrue(v.allowed(units,px,0))
        v=screening_venue('BTCUSDT')
        pos=Position('BTCUSDT',-1,fixture().bars[0],.02,ExitPolicy(),v)
        self.assertEqual(Portfolio(Limits()).allocate(pos,{}, {},'fixed',365),'short_unavailable')

    def test_clean_feeds(self):
        for sym in ['AAPL','BTCUSDT','ETHUSDT','EURUSD']:
            b=load_series(sym,'1d')
            self.assertTrue(Series(sym,'1d',b).bars)
            self.assertTrue(all(bool(x.ask)==(sym=='EURUSD') for x in b))
            self.assertTrue(any(x.complete for x in b))

    def test_holdout(self):
        for frame in ('1m','5m','1d'):
            with self.assertRaises(ValueError):
                load_series('ETHUSDT',frame,'2021-11-01','2021-12-02')

    def test_cash_without_weekly_history(self):
        s=Series('EURUSD','1w',load_series('EURUSD','1w'))
        self.assertTrue(all(any(s.issues[i-14:i-1]) or not s.bars[i].available
                            for i in range(14,len(s.bars))))
