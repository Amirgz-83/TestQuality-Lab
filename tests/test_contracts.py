"""Hand-calculated development fixtures; excluded from research input suites."""

import unittest
from testquality_lab.benchmark.validator import validate_registration
from testquality_lab.benchmark.pricing import calculate_total
from testquality_lab.benchmark.intervals import overlap_days
from testquality_lab.oracles import registration_oracle, pricing_oracle, interval_oracle

# The expected values below are written from the specification, not computed
# by either the reference oracle or the implementation under test.
REGISTRATION = (
    ((30, "Alice_1", "abc12345"), True),
    ((45, "Bob", "x9 !abcd"), True),
    ((30, "alice-name", "abc12345"), False),
    ((30, " alice", "abc12345"), False),
    ((30, "Alice", "abcdefgh"), False),
    ((30, "Alice", "12345678"), False),
    ((30, "Alice", "abc12\t45"), False),
    ((30, "Alice", "abc1234é"), False),
    ((30, "Ålice", "abc12345"), False),
    ((30, "Alice", "abcde１２３"), False),
    ((True, "Alice", "abc12345"), TypeError),
    ((30, None, "abc12345"), TypeError),
    ((30, "Alice", 12345678), TypeError),
)
PRICING = (
    ((250, 2, False), 500),
    ((250, 2, True), 475),
    ((200, 7, False), 1330),
    ((200, 7, True), 1260),
    ((125, 12, False), 1350),
    ((125, 12, True), 1275),
    ((101, 7, True), 636),
    ((1, 2, True), 1),
    ((-10, 4, False), ValueError),
    ((100, -2, False), ValueError),
    ((True, 4, False), TypeError),
    ((100, 4.0, False), TypeError),
    ((100, 4, 1), TypeError),
    ((-10, 4, 1), TypeError),
)
INTERVALS = (
    (("2024-05-01", "2024-05-10", "2024-05-04", "2024-05-07"), 4),
    (("2024-05-04", "2024-05-07", "2024-05-01", "2024-05-10"), 4),
    (("2024-05-01", "2024-05-10", "2024-05-01", "2024-05-10"), 10),
    (("2024-05-01", "2024-05-03", "2024-05-07", "2024-05-10"), 0),
    (("2023-12-30", "2024-01-03", "2023-12-31", "2024-01-02"), 3),
    (("2024-02-28", "2024-03-02", "2024-02-29", "2024-03-01"), 2),
    (("2023-02-29", "2023-03-02", "2023-03-01", "2023-03-02"), ValueError),
    (("2024-04-31", "2024-05-02", "2024-05-01", "2024-05-02"), ValueError),
    (("2024-5-01", "2024-05-02", "2024-05-01", "2024-05-02"), ValueError),
    (("2024-05-03", "2024-05-01", "2024-05-01", "2024-05-02"), ValueError),
    (("2024-05-01", "2024-05-02", "2024-05-03", "2024-05-01"), ValueError),
    (("2024-05-01", "2024-05-02", None, "2024-05-02"), TypeError),
    (("invalid", "2024-05-02", None, "2024-05-02"), TypeError),
)


class ContractTests(unittest.TestCase):
    def check_cases(self, function, cases):
        for args, expected in cases:
            with self.subTest(function=function.__name__, args=args):
                if isinstance(expected, type) and issubclass(expected, Exception):
                    with self.assertRaises(expected) as cm:
                        function(*args)
                    self.assertIs(type(cm.exception), expected)
                else:
                    actual = function(*args)
                    self.assertIs(type(actual), type(expected))
                    self.assertEqual(actual, expected)

    def test_registration_implementation(self):
        self.check_cases(validate_registration, REGISTRATION)

    def test_registration_oracle(self):
        self.check_cases(registration_oracle, REGISTRATION)

    def test_pricing_implementation(self):
        self.check_cases(calculate_total, PRICING)

    def test_pricing_oracle(self):
        self.check_cases(pricing_oracle, PRICING)

    def test_intervals_implementation(self):
        self.check_cases(overlap_days, INTERVALS)

    def test_intervals_oracle(self):
        self.check_cases(interval_oracle, INTERVALS)
