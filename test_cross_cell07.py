import unittest
from cross_cell07 import DEST, ROOT, Path, json, np, pd, sha, load_cells, unit, relation


class CrossCell(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = load_cells()
        cls.report = json.loads((DEST/'report.json').read_text())
        cls.rows = pd.read_csv(DEST/'full.csv')

    def test_artifacts(self):
        self.assertEqual(self.report['inputs'], sha(ROOT/'report.json'))
        self.assertEqual(self.report['script'], sha(Path('cross_cell07.py')))
        for m,h in self.report['hashes'].items():
            file = DEST/(m+'.csv')
            self.assertEqual(sha(file),h)
            frame = pd.read_csv(file)
            s = self.report['samples'][m]
            self.assertEqual(len(frame),s['cells']*(s['cells']-1)//2)
            self.assertEqual(s['pairs'],frame.pairs.sum())
            self.assertFalse(frame.duplicated(['left','right']).any())

    def test_pooled(self):
        y = unit(np.vstack([v[0] for v in self.cells.values()]))
        eigen = np.linalg.eigvalsh(y.T@y)
        s = self.report['samples']['full']
        self.assertAlmostEqual(eigen.sum()**2/(eigen@eigen),s['pooled_ratio'])
        c = pd.read_csv(ROOT/'counts.csv').query('supported>0')
        expected = len(y)**2/(c.supported**2/c.participation_ratio).sum()
        self.assertAlmostEqual(expected,s['block_ratio'])

    def test_all_blocks(self):
        for row in self.rows.itertuples():
            a,_,u = self.cells[row.left]
            b,_,v = self.cells[row.right]
            self.assertEqual(row.pairs,len(a)*len(b))
            self.assertEqual(row.relation,relation(row.left,row.right))
            corr = np.corrcoef(a,b)[:len(a),len(a):]
            self.assertLess(abs(corr).max(),.90)
            self.assertAlmostEqual(np.median(abs(corr)),row.median_abs)
            shared = u.keys() & v.keys()
            self.assertEqual(len(shared),row.shared_rules)
            self.assertAlmostEqual(np.median([abs(corr[u[k],v[k]]) for k in shared]),
                                   row.matched_median_abs)
