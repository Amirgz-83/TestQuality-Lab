"""Development acceptance checks; not main experimental input suites."""

import unittest
from testquality_lab.benchmark.validator import validate_registration
from testquality_lab.benchmark.pricing import calculate_total
from testquality_lab.benchmark.intervals import overlap_days


class CoreSmokeTests(unittest.TestCase):
    def test_validator_valid(self):
        for args in [(18, "abc", "pass1234"), (65, "A_1", "abcdefg1"),
                     (30, "A" * 16, "a1" + " " * 30)]:
            with self.subTest(args=args):
                self.assertIs(validate_registration(*args), True)

    def test_validator_invalid(self):
        for args in [(17, "abc", "pass1234"), (66, "A_1", "abcdefg1"),
                     (18, "1ab", "pass1234"), (18, "abc", "password"),
                     (18, "abé", "pass1234"), (18, "abc", "pass12\n4"),
                     (18, "abc", "12345678"), (18, "", "pass1234")]:
            with self.subTest(args=args):
                self.assertIs(validate_registration(*args), False)

    def test_validator_types(self):
        for args in [(True, "abc", "pass1234"), (18.0, "abc", "pass1234"),
                     (18, None, "pass1234"), (18, "abc", 12345678)]:
            with self.subTest(args=args), self.assertRaises(TypeError):
                validate_registration(*args)

    def test_pricing_values(self):
        for args, expected in [((100, 4, False), 400), ((100, 5, False), 475),
                               ((100, 10, True), 850), ((101, 1, True), 95),
                               ((0, 1, False), 0), ((100000, 100, True), 8500000)]:
            with self.subTest(args=args):
                self.assertEqual(calculate_total(*args), expected)

    def test_pricing_invalid(self):
        for args in [(100, 0, False), (100, 101, False), (-1, 1, False),
                     (100001, 1, True)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                calculate_total(*args)

    def test_pricing_types(self):
        for args in [(True, 1, False), (100, False, True), (100, 1, 1),
                     (100.0, 1, True)]:
            with self.subTest(args=args), self.assertRaises(TypeError):
                calculate_total(*args)

    def test_overlap_values(self):
        for args, expected in [
            (("2024-02-28", "2024-03-01", "2024-02-29", "2024-03-02"), 2),
            (("2024-01-01", "2024-01-02", "2024-01-02", "2024-01-03"), 1),
            (("2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"), 0),
            (("2000-01-01", "2099-12-31", "2099-12-31", "2099-12-31"), 1),
        ]:
            with self.subTest(args=args):
                self.assertEqual(overlap_days(*args), expected)

    def test_overlap_invalid(self):
        for bad in ["2023-02-29", "2024-2-01", "20240201", "1999-12-31",
                    "2100-01-01", "٢٠٢٤-01-01", "2024-01-01\n"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                overlap_days(bad, "2024-03-01", "2024-01-01", "2024-03-01")
        with self.assertRaises(ValueError):
            overlap_days("2024-03-01", "2024-01-01", "2024-01-01", "2024-03-01")
        with self.assertRaises(ValueError):
            overlap_days("2024-01-01", "2024-03-01", "2024-03-01", "2024-01-01")

    def test_overlap_types(self):
        with self.assertRaises(TypeError):
            overlap_days("2024-01-01", "2024-03-01", None, "2024-03-01")


if __name__ == "__main__":
    unittest.main()
