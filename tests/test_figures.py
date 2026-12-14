import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from plot_results import figures

class FigureTests(unittest.TestCase):
    def test_reproducible_vectors_and_hashes(self):
        with tempfile.TemporaryDirectory() as t:
            a,b=Path(t)/'a',Path(t)/'b'
            first=figures(ROOT/'data/main/main-001',a)
            second=figures(ROOT/'data/main/main-001',b)
            self.assertEqual(first,second)
            self.assertEqual(len(first['files']),6)
            for name,digest in first['files'].items():
                self.assertEqual(ET.parse(a/name).getroot().tag,'{http://www.w3.org/2000/svg}svg')
                self.assertEqual(hashlib.sha256((a/name).read_bytes()).hexdigest(),digest)
                self.assertEqual((a/name).read_bytes(),(b/name).read_bytes())
            self.assertEqual(json.loads((a/'manifest.json').read_text()),first)
            self.assertIn('40/45',(a/'04_equal_coverage.svg').read_text())
            self.assertIn('24.00 pp',(a/'05_matched_contrasts.svg').read_text())
    def test_existing_output_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError): figures(ROOT/'data/main/main-001',Path(t))
    def test_raw_data_output_rejected(self):
        with self.assertRaises(ValueError): figures(ROOT/'data/main/main-001',ROOT/'data/main/main-001/never_write_figures')
