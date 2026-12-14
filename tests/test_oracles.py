"""Check the case protocol without obtaining expected values from the target."""

import ast
import inspect
import json
import unittest
from testquality_lab import oracles


class OracleProtocolTests(unittest.TestCase):
    def test_boolean_result(self):
        actual = oracles.expected_outcome("validator", [30, "Alice", "abc12345"])
        self.assertEqual(actual, {"kind": "return", "value": True})
        self.assertIs(actual["value"], True)

    def test_integer_result(self):
        actual = oracles.expected_outcome("pricing", [101, 7, True])
        self.assertEqual(actual, {"kind": "return", "value": 636})
        self.assertIs(type(actual["value"]), int)

    def test_value_error(self):
        self.assertEqual(oracles.expected_outcome("pricing", [100, 0, False]),
                         {"kind": "exception", "type": "ValueError"})

    def test_type_error(self):
        self.assertEqual(oracles.expected_outcome("validator", [False, "Alice", "abc12345"]),
                         {"kind": "exception", "type": "TypeError"})

    def test_json_roundtrip(self):
        result = oracles.expected_outcome("intervals", ["2024-01-01"] * 4)
        self.assertEqual(json.loads(json.dumps(result)), {"kind": "return", "value": 1})

    def test_unknown_module(self):
        with self.assertRaises(KeyError):
            oracles.expected_outcome("unknown", [])

    def test_bad_case_arity(self):
        with self.assertRaises(ValueError):
            oracles.expected_outcome("validator", [30])

    def test_bad_case_container(self):
        with self.assertRaises(ValueError):
            oracles.expected_outcome("pricing", "abc")

    def test_no_direct_benchmark_import(self):
        tree = ast.parse(inspect.getsource(oracles))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotIn("testquality_lab", alias.name)
            elif isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0)
                self.assertNotIn("testquality_lab", node.module or "")
