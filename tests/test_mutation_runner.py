"""Development verification; never included in the main experiment."""
from dataclasses import replace
from pathlib import Path
import unittest

from testquality_lab.mutation_engine import generate_mutants
from testquality_lab.mutation_runner import evaluate_source, require_baseline, run_mutant
from testquality_lab.oracles import expected_outcome

ROOT = Path(__file__).resolve().parents[1] / "src/testquality_lab/benchmark"


def case(module, *args):
    return {"args": list(args), "expected": expected_outcome(module, args)}


class MutationRunnerTests(unittest.TestCase):
    def setUp(self):
        self.original = (ROOT / "validator.py").read_text(encoding="utf-8")
        line = next(i for i, text in enumerate(self.original.splitlines(), 1) if "if age < 18" in text)
        self.mutant = next(m for m in generate_mutants("validator", self.original)
                           if m.operator == "boundary" and m.location.startswith(f"{line}:")
                           and m.original_expression == "Lt()")
        self.edge = case("validator", 18, "abc", "pass1234")
        self.normal = case("validator", 30, "abc", "pass1234")

    def test_three_original_baselines(self):
        rows = {"validator": [self.edge, case("validator", True, "abc", "pass1234")],
                "pricing": [case("pricing", 100, 10, True), case("pricing", -1, 1, False)],
                "intervals": [case("intervals", "2024-01-01", "2024-01-02", "2024-01-02", "2024-01-03")]}
        for module, cases in rows.items():
            with self.subTest(module=module):
                result = require_baseline(module, (ROOT / (module + ".py")).read_text(encoding="utf-8"), cases)
                self.assertEqual(result.executed_input_count, len(cases))

    def test_known_killed_and_full_count(self):
        result = run_mutant(self.mutant, self.original, [self.edge, self.normal])
        self.assertEqual((result.outcome, result.executed_input_count, result.mismatch_indices), ("KILLED", 2, (0,)))

    def test_known_survivor(self):
        result = run_mutant(self.mutant, self.original, [self.normal])
        self.assertEqual((result.outcome, result.mismatch_indices), ("SURVIVED", ()))

    def test_return_type_matters(self):
        result = evaluate_source("validator", "def validate_registration(*args): return 1", [self.edge])
        self.assertEqual(result.outcome, "KILLED")

    def test_target_exception_is_behavior(self):
        result = evaluate_source("validator", "def validate_registration(*args): raise ZeroDivisionError()", [self.edge])
        self.assertEqual(result.outcome, "KILLED")

    def test_load_failure_is_error(self):
        result = evaluate_source("validator", "raise RuntimeError('load failed')", [self.edge])
        self.assertEqual((result.outcome, result.executed_input_count), ("ERROR", None))

    def test_timeout_has_no_invented_count(self):
        result = evaluate_source("validator", "def validate_registration(*args):\n while True: pass", [self.edge], timeout=0.5)
        self.assertEqual((result.outcome, result.executed_input_count), ("TIMEOUT", None))

    def test_invalid_syntax(self):
        result = evaluate_source("validator", "def broken(", [self.edge])
        self.assertEqual((result.outcome, result.executed_input_count), ("INVALID", 0))

    def test_reject_invalid_frozen_case(self):
        with self.assertRaises(ValueError):
            evaluate_source("validator", self.original, [{"args": self.edge["args"], "expected": {"kind": "return", "value": 1}}])

    def test_reject_bad_baseline(self):
        with self.assertRaises(RuntimeError):
            require_baseline("validator", "def validate_registration(*args): return False", [self.edge])

    def test_revision_and_candidate_integrity(self):
        for mutant, original in ((self.mutant, self.original + "\n# change"),
                                 (replace(self.mutant, source="pass"), self.original),
                                 (replace(self.mutant, validation_status="INVALID"), self.original)):
            with self.assertRaises(ValueError):
                run_mutant(mutant, original, [self.edge])

    def test_original_source_preserved(self):
        path = ROOT / "validator.py"
        before = path.read_bytes()
        run_mutant(self.mutant, self.original, [self.edge])
        self.assertEqual(path.read_bytes(), before)
