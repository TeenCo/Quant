"""Checks on private audit evidence only. No replay or DuckDB required."""
import csv
import hashlib
import json
import lzma
import struct
import unittest
from collections import Counter
from pathlib import Path

BASE = Path('market_data/pre_seed_07/reconcile/veto_review')
ROOT = BASE/'endpoints'


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


class ClosingEvidence(unittest.TestCase):
    def test_hashes(self):
        report = json.loads((ROOT/'report.json').read_text())
        for name,h in report['hashes'].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),h)
        for name,h in report['inputs'].items():
            with Path(name).open('rb') as f:
                self.assertEqual(hashlib.file_digest(f,'sha256').hexdigest(),h)

    def test_coverage(self):
        expected = Counter((r['key'],r['index'],int(r['end_minute'])-1)
                           for r in read(BASE/'events.csv') if r['missing']=='1')
        rows = read(ROOT/'occurrences.csv')
        self.assertEqual(expected,Counter((r['key'],r['index'],int(r['t'])) for r in rows))
        self.assertEqual((len(rows),len({r['t'] for r in rows}),len({r['utc'][:10] for r in rows})),
                         (34,13,11))
        self.assertTrue(all(int(r['last_minute'])<int(r['t']) for r in rows))
        self.assertEqual(Counter(r['result'] for r in rows),
                         dict(missing_primary=18,conflicting_timestamp=3,
                              no_update_direct_ticks=11,silent_hour_both_candle_sides=2))

    def test_fx_direct(self):
        count = 0
        for r in read(ROOT/'eurusd.csv'):
            end = (int(r['t'])+1)*60000
            self.assertLess(int(r['last_ms']),end-60000)
            self.assertGreaterEqual(int(r['next_ms']),end)
            for name in r['evidence'].split('|'):
                raw = lzma.decompress((BASE.parent/name).read_bytes())
                if name[0:4]=='2020':
                    hour = (int(r['t'])//60)%24
                    candles = list(struct.iter_unpack('>5If',raw))
                    self.assertTrue(any(x[-1]>0 for x in candles))
                    self.assertFalse(any(x[0]//3600==hour and x[-1]>0 for x in candles))
                else:
                    ticks = list(struct.iter_unpack('>3I2f',raw))
                    self.assertEqual(len(ticks),int(r['direct_ticks']))
                    self.assertEqual(max(t[0] for t in ticks)+end-3600000,int(r['last_ms']))
                    count += len(ticks)
        self.assertEqual(count,4809)

    def test_equity(self):
        data = read(ROOT/'aapl.csv')
        self.assertEqual(Counter(r['primary_rows'] for r in data),{'2':1,'0':6})
        for row in data:
            residual = float(row['alternate_minute'])*float(row['basis_factor'])/float(row['daily_reference'])-1
            self.assertAlmostEqual(residual*10000,float(row['scaled_vs_daily_bp']))
            if row['primary_rows']=='2':
                candidates = json.loads(row['primary_closes'])
                self.assertEqual(len(set(candidates)),2)
                self.assertIn(round(float(row['daily_reference']),2),candidates)
