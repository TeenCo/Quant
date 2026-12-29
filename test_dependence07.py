import unittest
from dependence07 import ROOT, OUT, np, pd, json, sha, daily, LO, DAYS, Path


class CorrectedGroups(unittest.TestCase):
    def test_calendar(self):
        y = daily(LO + np.array([100, 86400, 3*86400]), [105, 110, 99], 100)
        self.assertEqual(len(y), DAYS)
        np.testing.assert_allclose(y[:4], [.1, 0, -.1, 0])
        self.assertFalse(y[4:].any())

    def test_manifest(self):
        report = json.loads((ROOT/'report.json').read_text())
        self.assertEqual(report['attribution'], sha(OUT/'attribution.json'))
        self.assertEqual(report['script'], sha(Path('dependence07.py')))
        for name, h in report['hashes'].items():
            self.assertEqual(sha(ROOT/name), h)
        groups = pd.read_csv(ROOT/'groups.csv')
        causes = pd.read_csv(OUT/'path_causes.csv')
        pd.testing.assert_frame_equal(groups[['key','rule','path_sha','category']],
                                      causes[['key','rule','path_sha','category']])
        hist = pd.read_csv(ROOT/'states.csv', index_col=0)
        self.assertEqual(hist.values.sum(), 190360)
        self.assertEqual(hist.columns[hist.sum()==0].tolist(), ['25','36'])
        for row in pd.read_csv(OUT/'witness.csv').itertuples():
            self.assertEqual(np.load(ROOT/(row.cell+'_states.npy'))[row.bar], row.state)

    def test_first_anchor(self):
        data = pd.read_csv(ROOT/'groups.csv', keep_default_na=False)
        for cell in pd.read_csv(ROOT/'counts.csv').itertuples():
            rows = data[data.key==cell.key]
            y = np.load(ROOT/(cell.key+'.npy'))
            self.assertEqual(y.shape, (cell.active, DAYS))
            valid = (rows.trades.to_numpy()>=30) & ((y!=0).sum(1)>=30) & (y.std(1)>0)
            np.testing.assert_array_equal(valid, rows.dependency!='')
            self.assertEqual(valid.sum(), cell.supported)
            self.assertEqual(rows.joint.nunique(), cell.combined)
            self.assertEqual(rows.behaviour.nunique(), cell.behaviour)
            if not valid.any():
                continue
            corr = np.atleast_2d(np.corrcoef(y[valid]))
            anchors = []
            names = rows.rule.to_numpy()[valid]
            for i, row in enumerate(rows[valid].itertuples()):
                hits = np.flatnonzero(abs(corr[i, anchors])>=.90)
                if not hits.size:
                    anchors.append(i)
                j = anchors[hits[0]] if hits.size else i
                self.assertEqual(row.dependency, names[j])
                self.assertAlmostEqual(float(row.anchor_corr), corr[i,j], places=11)
            self.assertEqual(len(anchors), cell.dependency)
