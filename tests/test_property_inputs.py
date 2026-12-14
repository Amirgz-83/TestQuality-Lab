"""Development checks; not main experimental observations."""
import json
import unittest

from hypothesis import given, seed, settings, Phase, strategies as st
from testquality_lab.inputs import MODULES, BUDGETS, CATALOG_STRATEGIES, prepare_cases
from testquality_lab.property_inputs import STRATEGIES, prepare_suite, prepare_property_cases
from testquality_lab.benchmark.validator import validate_registration
from testquality_lab.benchmark.pricing import calculate_total
from testquality_lab.benchmark.intervals import overlap_days

TARGETS = dict(zip(MODULES, (validate_registration, calculate_total, overlap_days)))


def actual(module, args):
    try:
        return {"kind": "return", "value": TARGETS[module](*args)}
    except (TypeError, ValueError) as exc:
        return {"kind": "exception", "type": type(exc).__name__}


class PropertyInputTests(unittest.TestCase):
    def test_nested_budgets_and_seed_replay(self):
        for module in MODULES:
            for number in (101, 202, 303, 991):
                with self.subTest(module=module, seed=number):
                    full = prepare_property_cases(module, number, 50)
                    self.assertEqual(len(full), 50)
                    self.assertEqual(full, prepare_property_cases(module, number, 50))
                    for budget in (10, 25):
                        self.assertEqual(full[:budget], prepare_property_cases(module, number, budget))

    def test_seed_changes_sequence(self):
        for module in MODULES:
            self.assertNotEqual(prepare_property_cases(module, 101, 50),
                                prepare_property_cases(module, 202, 50))

    def test_json_and_oracle_agreement(self):
        for module in MODULES:
            for number in (101, 202, 303, 991):
                for row in prepare_property_cases(module, number, 50):
                    with self.subTest(module=module, args=row['args']):
                        self.assertEqual(row, json.loads(json.dumps(row, allow_nan=False)))
                        self.assertEqual(json.dumps(row['expected'], sort_keys=True),
                                         json.dumps(actual(module, row['args']), sort_keys=True))

    def test_common_interface(self):
        self.assertEqual(STRATEGIES, ("example", "boundary", "property"))
        for module in MODULES:
            for strategy in CATALOG_STRATEGIES:
                self.assertEqual(prepare_suite(module, strategy, 101, 10),
                                 prepare_cases(module, strategy, 101, 10))

    def test_invalid_parameters(self):
        for args in (("missing", 101, 10), ("pricing", True, 10),
                     ("pricing", 101, 11), ("pricing", 101, 10.0)):
            with self.assertRaises(ValueError):
                prepare_property_cases(*args)

    @seed(901)
    @settings(max_examples=50, database=None, deadline=None, phases=(Phase.generate, Phase.shrink))
    @given(price=st.integers(0, 100_000), qty=st.integers(1, 100))
    def test_member_price_never_higher(self, price, qty):
        self.assertLessEqual(calculate_total(price, qty, True), calculate_total(price, qty, False))

    @seed(902)
    @settings(max_examples=50, database=None, deadline=None, phases=(Phase.generate, Phase.shrink))
    @given(age=st.integers(18, 65))
    def test_valid_age_with_fixed_valid_credentials(self, age):
        self.assertIs(validate_registration(age, "Example_1", "sample123"), True)

    @seed(903)
    @settings(max_examples=50, database=None, deadline=None, phases=(Phase.generate, Phase.shrink))
    @given(a=st.integers(1, 25), b=st.integers(1, 25), c=st.integers(1, 25), d=st.integers(1, 25))
    def test_interval_symmetry(self, a, b, c, d):
        a, b = sorted((a, b))
        c, d = sorted((c, d))
        args = tuple(f"2024-02-{x:02d}" for x in (a, b, c, d))
        self.assertEqual(overlap_days(*args), overlap_days(*args[2:], *args[:2]))
