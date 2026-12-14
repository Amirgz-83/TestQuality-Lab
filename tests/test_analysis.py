"""Regression and method checks for the descriptive analysis."""
import importlib.util
import json
import math
import shutil
import tempfile
import unittest
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('analyze_results', ROOT/'scripts/analyze_results.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
DATA = Path(os.environ.get('TQL_ANALYSIS_DATA', ROOT/'data/main/main-001'))

class AnalysisTests(unittest.TestCase):
    def test_average_tie_ranks(self):
        self.assertEqual(a.rank([9, 3, 3, 6]), [4, 1.5, 1.5, 3])

    def test_perfect_correlations(self):
        self.assertAlmostEqual(a.spearman([1,2,3],[2,4,6]),1)
        self.assertAlmostEqual(a.spearman([1,2,3],[6,4,2]),-1)

    def test_undefined_correlation(self):
        self.assertIsNone(a.spearman([2,2,2],[1,2,3]))
        self.assertIsNone(a.spearman([1],[2]))

    def test_tied_correlation(self):
        self.assertAlmostEqual(a.spearman([1,2,2,4],[1,3,2,4]), math.sqrt(.9))

    def test_duplicate_rejection(self):
        with self.assertRaises(ValueError):
            a.unique([{'id':1},{'id':1}],lambda x:x['id'])

    def test_real_data_reproducibility(self):
        r,t=a.analyze(DATA)
        self.assertEqual((r['suites'],r['pairs'],r['killed']),(81,1755,1014))
        self.assertAlmostEqual(r['H1']['median_rho'],0.6766080106446328)
        self.assertEqual((r['H2']['eligible'],r['H2']['threshold_met']),(45,40))
        self.assertEqual((r['H2']['same_seed_eligible'],r['H2']['same_seed_threshold_met']),(16,12))
        self.assertAlmostEqual(r['H3']['median_delta_pp'],24)
        self.assertEqual(len(t['matched_seed_differences']),81)
        self.assertEqual(len(t['condition_differences']),27)
        self.assertTrue(all(r[h]['status']=='Supported' for h in ('H1','H2','H3')))

    def test_corrupt_payload_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'main'; shutil.copytree(DATA,target)
            f=target/'coverage.csv'; f.write_bytes(f.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Hash mismatch: coverage.csv'):
                a.analyze(target)

    def test_noncomparable_outcomes_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/'main'; shutil.copytree(DATA,target)
            f=target/'completion.json'; c=json.loads(f.read_text()); c['unresolved_pairs']=1; f.write_text(json.dumps(c))
            with self.assertRaisesRegex(ValueError,'Unresolved pairs'):
                a.analyze(target)

if __name__=='__main__': unittest.main()
