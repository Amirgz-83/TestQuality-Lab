"""Engineering checks for the pilot controller, not pilot observations."""
import importlib.util
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from testquality_lab.inputs import prepare_cases
from testquality_lab.mutation_runner import RunResult

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('pilot_controller', ROOT/'experiments/run_pilot.py')
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)


class PilotControllerTests(unittest.TestCase):
    def test_freeze_structure(self):
        # Stand-in for property generation in this controller-only fixture.
        # The real Hypothesis integration is checked by the development suite.
        def prepare(module, strategy, seed, budget):
            return prepare_cases(module, 'example' if strategy == 'property' else strategy, seed, budget)
        sources = {m: (ROOT/'src/testquality_lab/benchmark'/f'{m}.py').read_text(encoding='utf-8') for m in pilot.MODULES}
        suites, manifest, selected = pilot.freeze(sources, prepare)
        self.assertEqual(len(suites), 9)
        self.assertEqual(sum(len(selected[s['module']]) for s in suites), 15)
        self.assertEqual(sum(m['pilot_selected'] for m in manifest), 5)
        self.assertTrue(all(len(s['cases']) == 10 and s['seed'] == 991 for s in suites))
        self.assertEqual(pilot.freeze(sources, prepare)[0], suites)

    def test_retry_error_only(self):
        runner = Mock(side_effect=[RunResult('ERROR', 5, 10, None), RunResult('KILLED', 7, 10, 10, (0,))])
        attempts = pilot.execute_pair(None, '', [], runner)
        self.assertEqual([a['outcome'] for a in attempts], ['ERROR','KILLED'])
        self.assertEqual(runner.call_count, 2)

    def test_timeout_not_retried(self):
        runner = Mock(return_value=RunResult('TIMEOUT', 5, 10, None))
        attempts = pilot.execute_pair(None, '', [], runner)
        self.assertEqual(len(attempts), 1)
        self.assertIsNone(attempts[0]['executed_input_count'])

    def test_common_evaluable(self):
        suites = [{'suite_id': s, 'module': 'validator'} for s in ('a','b','c')]
        records = [{'suite_id': s, 'mutant_id': m, 'attempts': [{'outcome': outcome}]}
                   for s,m,outcome in [('a','m1','KILLED'),('b','m1','SURVIVED'),('c','m1','KILLED'),
                                       ('a','m2','KILLED'),('b','m2','ERROR'),('c','m2','SURVIVED')]]
        rows = pilot.summarize(suites, records)
        self.assertEqual([r['common_evaluable'] for r in rows], [1,1,1])
        self.assertEqual([r['pilot_score'] for r in rows], [100,0,100])

    def test_no_evaluable_is_null(self):
        rows = pilot.summarize([{'suite_id':'a','module':'validator'}], [])
        self.assertIsNone(rows[0]['pilot_score'])

    def test_duplicate_rejected(self):
        row = {'suite_id':'a','mutant_id':'x','attempts':[{'outcome':'KILLED'}]}
        with self.assertRaises(RuntimeError):
            pilot.summarize([{'suite_id':'a','module':'validator'}], [row,row])
