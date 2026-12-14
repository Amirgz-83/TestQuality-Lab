"""Measurement engineering fixtures; not experimental observations."""
import statistics
import unittest
from unittest.mock import patch

from testquality_lab.inputs import prepare_cases
from testquality_lab.measurement import BENCHMARK, _percentage, measure_suite


class MeasurementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = prepare_cases('pricing', 'example', 101, 10)
        cls.result = measure_suite('pricing', cls.cases)

    def test_statement_counts(self):
        r = self.result
        self.assertGreater(r['total_statements'], 0)
        self.assertEqual(r['line_coverage'], 100*r['covered_statements']/r['total_statements'])

    def test_branch_counts(self):
        r = self.result
        self.assertGreater(r['total_branches'], 0)
        self.assertEqual(r['branch_coverage'], 100*r['covered_branches']/r['total_branches'])
        self.assertEqual(len(r['executed_branches']), r['covered_branches'])

    def test_timing_repetitions(self):
        r = self.result
        self.assertEqual(len(r['duration_ns']), 5)
        self.assertTrue(all(type(n) is int and n > 0 for n in r['duration_ns']))
        self.assertEqual(r['median_duration_ns'], statistics.median(r['duration_ns']))

    def test_all_modules_and_source_integrity(self):
        for module in ('validator', 'pricing', 'intervals'):
            with self.subTest(module=module):
                path = BENCHMARK / (module + '.py')
                original = path.read_bytes()
                result = measure_suite(module, prepare_cases(module, 'boundary', 101, 10))
                self.assertEqual(result['actual_input_count'], 10)
                self.assertEqual(original, path.read_bytes())

    def test_reject_wrong_oracle(self):
        wrong = [dict(self.cases[0], expected={'kind':'return','value': 'incorrect'})]
        with self.assertRaises(ValueError):
            measure_suite('pricing', wrong)

    def test_zero_denominator(self):
        self.assertIsNone(_percentage(0, 0))

    def test_reject_failed_baseline(self):
        with patch('testquality_lab.measurement.require_baseline', side_effect=RuntimeError('fixture')):
            with self.assertRaises(RuntimeError):
                measure_suite('pricing', self.cases)
