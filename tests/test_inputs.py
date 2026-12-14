"""Verification of catalog preparation, not main mutation observations."""
import json
import unittest
from testquality_lab.inputs import MODULES, CATALOG_STRATEGIES, BUDGETS, input_catalog, prepare_cases
from testquality_lab.benchmark.validator import validate_registration
from testquality_lab.benchmark.pricing import calculate_total
from testquality_lab.benchmark.intervals import overlap_days
from testquality_lab.oracles import expected_outcome

TARGETS = dict(zip(MODULES, (validate_registration, calculate_total, overlap_days)))


def actual_outcome(function, args):
    try:
        return {"kind": "return", "value": function(*args)}
    except (TypeError, ValueError) as exc:
        return {"kind": "exception", "type": type(exc).__name__}


class InputPreparationTests(unittest.TestCase):
    def test_catalog_size_and_uniqueness(self):
        for m in MODULES:
            for s in CATALOG_STRATEGIES:
                with self.subTest(module=m, strategy=s):
                    rows = input_catalog(m, s)
                    self.assertGreaterEqual(len(rows), 50)
                    self.assertEqual(len(rows), len({json.dumps(x) for x in rows}))

    def test_catalog_contract_agreement(self):
        for m in MODULES:
            for s in CATALOG_STRATEGIES:
                for args in input_catalog(m, s):
                    with self.subTest(module=m, strategy=s, args=args):
                        actual = actual_outcome(TARGETS[m], args)
                        expected = expected_outcome(m, args)
                        self.assertEqual(json.dumps(actual, sort_keys=True), json.dumps(expected, sort_keys=True))

    def test_seed_and_nested_budgets(self):
        for m in MODULES:
            for s in CATALOG_STRATEGIES:
                for seed in (101, 202, 303, 991):
                    with self.subTest(module=m, strategy=s, seed=seed):
                        largest = prepare_cases(m, s, seed, 50)
                        self.assertEqual(largest, prepare_cases(m, s, seed, 50))
                        for budget in BUDGETS:
                            rows = prepare_cases(m, s, seed, budget)
                            self.assertEqual(len(rows), budget)
                            self.assertEqual(rows, largest[:budget])
                        self.assertEqual(len({json.dumps(r['args']) for r in largest}), 50)

    def test_seed_changes_order(self):
        for m in MODULES:
            for s in CATALOG_STRATEGIES:
                self.assertNotEqual(prepare_cases(m,s,101,50), prepare_cases(m,s,202,50))

    def test_json_roundtrip(self):
        for m in MODULES:
            for s in CATALOG_STRATEGIES:
                rows = prepare_cases(m,s,303,50)
                self.assertEqual(rows, json.loads(json.dumps(rows, allow_nan=False)))

    def test_invalid_parameters(self):
        for args in (("missing","example",101,10), ("pricing","missing",101,10),
                     ("pricing","example",101,11), ("pricing","example",True,10),
                     ("pricing","example",101,10.0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                prepare_cases(*args)

    def test_fresh_catalog(self):
        rows = input_catalog("validator","example")
        original = rows[0].copy()
        rows[0][0] = -999
        self.assertEqual(input_catalog("validator","example")[0], original)
