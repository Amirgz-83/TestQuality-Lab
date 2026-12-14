"""Main-study design checks without running the primary campaign."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'experiments'))
import run_main as main
from testquality_lab.inputs import prepare_cases


def fixture_prepare(module, strategy, seed, budget):
    # Engineering fixture only: never substitute this for the real campaign.
    return prepare_cases(module, 'boundary' if strategy == 'property' else strategy, seed, budget)


class MainControllerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sources = {m:(ROOT/'src/testquality_lab/benchmark'/f'{m}.py').read_text(encoding='utf-8-sig')
                   for m in main.MODULES}
        cls.sources = sources
        cls.suites, cls.manifest, cls.selected, cls.preparation_order = main.freeze(sources, fixture_prepare)
        cls.baseline, cls.pairs = main.execution_order(cls.suites, cls.selected)
        cls.records = [{'suite_id':s['suite_id'],'mutant_id':m.mutant_id,
                        'attempts':[{'outcome':'SURVIVED','duration_ns':1,
                                     'requested_input_count':s['budget'],'executed_input_count':s['budget'],
                                     'mismatch_indices':[],'diagnostic_message':''}]}
                       for s,m in cls.pairs]

    def test_design_size_and_separation(self):
        self.assertEqual(len(set(main.design())), 81)
        self.assertNotIn(991, main.SEEDS)
        self.assertEqual(len(self.pairs), 1755)
        self.assertEqual(sum(s['budget'] for s,m in self.pairs), 49725)
        self.assertEqual({m:len(v) for m,v in self.selected.items()}, main.EXPECTED_COUNTS)

    def test_reproducible_order(self):
        baseline, pairs = main.execution_order(list(reversed(self.suites)), self.selected)
        self.assertEqual([s['suite_id'] for s in baseline], [s['suite_id'] for s in self.baseline])
        self.assertEqual([(s['suite_id'],m.mutant_id) for s,m in pairs],
                         [(s['suite_id'],m.mutant_id) for s,m in self.pairs])
        self.assertNotEqual([s['suite_id'] for s in baseline], sorted(s['suite_id'] for s in baseline))

    def test_nested_budgets(self):
        groups = {(s['module'],s['strategy'],s['seed'],s['budget']):s['cases'] for s in self.suites}
        for (module,strategy,seed,budget), cases in groups.items():
            self.assertEqual(main.canonical(cases), main.canonical(groups[module,strategy,seed,50][:budget]))

    def test_reject_generation_shortfall(self):
        with self.assertRaisesRegex(RuntimeError, 'shortfall'):
            main.freeze(self.sources, lambda *args: fixture_prepare(*args)[:-1])

    def test_common_denominator_and_timeout(self):
        records = copy.deepcopy(self.records)
        r = records[0]; module = r['suite_id'].split('-')[0]
        r['attempts'][0].update(outcome='TIMEOUT', executed_input_count=None)
        rows, exclusions = main.summarize(self.suites,self.selected,records)
        self.assertEqual(len(rows),81)
        self.assertEqual(len(exclusions),1)
        self.assertEqual(exclusions[0]['mutant_id'],r['mutant_id'])
        for row in rows:
            self.assertEqual(row['common_evaluable'],main.EXPECTED_COUNTS[row['module']]-(row['module']==module))
            self.assertEqual(row['mutation_score'],0)

    def test_incomplete_duplicate_and_retry_rejected(self):
        for records in (self.records[:-1], self.records+[self.records[0]]):
            with self.assertRaises(RuntimeError):
                main.validate_records(self.suites,self.selected,records)
        records = copy.deepcopy(self.records)
        records[0]['attempts'][0]['outcome']='ERROR'
        with self.assertRaisesRegex(RuntimeError,'Retry'):
            main.validate_records(self.suites,self.selected,records)
        first = records[0]['attempts'][0]
        records[0]['attempts'] = [first,dict(first,outcome='SURVIVED')]
        self.assertEqual(len(main.validate_records(self.suites,self.selected,records)),1755)

    def test_zero_common_denominator(self):
        records=copy.deepcopy(self.records)
        first_suite=next(s['suite_id'] for s in self.suites if s['module']=='validator')
        for r in records:
            if r['suite_id']==first_suite:
                r['attempts'][0].update(outcome='TIMEOUT',executed_input_count=None)
        rows,exclusions=main.summarize(self.suites,self.selected,records)
        self.assertEqual(len(exclusions),25)
        self.assertTrue(all(r['mutation_score'] is None for r in rows if r['module']=='validator'))

    def test_killed_indices_validation(self):
        records=copy.deepcopy(self.records)
        records[0]['attempts'][0].update(outcome='KILLED',mismatch_indices=[0])
        rows,_=main.summarize(self.suites,self.selected,records)
        row=next(r for r in rows if r['suite_id']==records[0]['suite_id'])
        self.assertAlmostEqual(row['mutation_score'],100/row['common_evaluable'])
        records[0]['attempts'][0]['mismatch_indices']=[]
        with self.assertRaisesRegex(RuntimeError,'mismatch indices'):
            main.validate_records(self.suites,self.selected,records)


if __name__ == '__main__':
    unittest.main()
