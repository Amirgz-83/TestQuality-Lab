"""Predefined example and boundary input catalogs for the research benchmark."""
from datetime import date, timedelta
import json
import random

from .oracles import expected_outcome

MODULES = ("validator", "pricing", "intervals")
CATALOG_STRATEGIES = ("example", "boundary")
BUDGETS = (10, 25, 50)


def _registration_example():
    rows = [(age, name, password) for age in (24, 35, 48, 57)
            for name in ("Alice_7", "Bobcat", "User42", "DemoUser")
            for password in ("sample123", "Example9!", "demo2026")]
    rows += [(age, name, password) for age in (12, 35, 80)
             for name, password in (("1alice", "sample123"),
                                    ("DemoUser", "lettersOnly"),
                                    ("DemoUser", "123456789"),
                                    ("bad-name", "demo2026"),
                                    ("DemoUser", "demo2026"))]
    return rows


def _registration_boundary():
    rows = [(age, name, "pass1234") for age in (17, 18, 19, 64, 65, 66)
            for name in ("abc", "A_1", "DemoUser", "A" * 16)]
    rows += [(30, "A" * n, "pass1234") for n in (0, 1, 2, 3, 4, 15, 16, 17)]
    rows += [(30, "abc", "a1" + "x" * (n - 2)) for n in (6, 7, 8, 9, 31, 32, 33, 34)]
    rows += [(30, ch + "ab", "pass1234") for ch in ("@", "A", "Z", "[", "`", "a", "z", "{", "0", "9", "_")]
    rows += [(30, "A" + ch + "b", "pass1234") for ch in ("/", "0", "9", ":", "_", "-", "é")]
    rows += [(30, "abc", "ab12345" + ch) for ch in ("\x1f", " ", "~", "\x7f", "é", "\n")]
    rows += [(30, "abc", p) for p in ("abcdefgh", "12345678", "abcdefg1", "a1234567")]
    rows += [(True, "abc", "pass1234"), (30, None, "pass1234"), (30, "abc", None)]
    return rows


def _pricing_example():
    rows = [(price, qty, member) for price in (125, 250, 799, 1200, 3500)
            for qty in (2, 7, 15, 30, 60, 80) for member in (False, True)]
    rows += [(-100, 7, False), (200000, 7, True), (500, -5, True),
             (500, 150, False), (500, 7, "yes"), ("500", 7, True)]
    return rows


def _pricing_boundary():
    rows = [(price, qty, member) for price in (101, 100)
            for qty in (0, 1, 2, 4, 5, 6, 9, 10, 11, 99, 100, 101)
            for member in (False, True)]
    rows += [(price, 5, member) for price in (-1, 0, 1, 99999, 100000, 100001)
             for member in (False, True)]
    rows += [(1, qty, member) for qty in (1, 4, 5, 9, 10) for member in (False, True)]
    rows += [(True, 5, False), (100, True, False), (100, 5, 1)]
    return rows


def _dates(anchor, offsets):
    return tuple((anchor + timedelta(days=d)).isoformat() for d in offsets)


def _interval_example():
    rows = []
    for anchor in (date(2008, 3, 10), date(2015, 6, 12), date(2024, 5, 10),
                   date(2030, 8, 10), date(2050, 4, 10), date(2080, 9, 10)):
        for offsets in ((0, 10, 3, 7), (0, 8, 4, 12), (4, 12, 0, 8),
                        (0, 5, 9, 15), (9, 15, 0, 5), (0, 10, 0, 10),
                        (2, 8, 0, 12), (0, 12, 2, 8), (0, 15, 5, 18),
                        (0, 8, 2, 10)):
            rows.append(_dates(anchor, offsets))
    rows += [(bad, "2024-05-15", "2024-05-10", "2024-05-20")
             for bad in ("not-a-date", "2024/05/10", "2024-13-10", "2024-05-40", None)]
    rows.append(("2024-05-20", "2024-05-10", "2024-05-12", "2024-05-15"))
    return rows


def _interval_boundary():
    rows = []
    for anchor in (date(2000, 2, 28), date(2023, 2, 28), date(2024, 2, 28),
                   date(2024, 12, 31), date(2099, 12, 29)):
        for offsets in ((-2, 0, 0, 2), (-2, 0, 1, 2), (-2, 0, -1, 2),
                        (0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 1, 1),
                        (0, 1, 0, 0), (1, 0, 0, 1), (0, 1, 1, 0),
                        (-1, 1, 0, 0)):
            rows.append(_dates(anchor, offsets))
    rows += [(bad, "2024-03-01", "2024-02-28", "2024-03-01")
             for bad in ("1999-12-31", "2000-01-01", "2000-01-02", "2099-12-31",
                         "2100-01-01", "2023-02-28", "2023-02-29", "2024-02-29",
                         "2024-02-30", "2024-04-30", "2024-04-31", "2024-00-01",
                         "2024-01-00", "2024-01-01\n", "2024-1-01", None)]
    rows += [(d, d, d, d) for d in ("1999-12-31", "2000-01-01", "2000-01-02",
                                    "2099-12-30", "2099-12-31", "2100-01-01")]
    return rows


_BUILDERS = {
    ("validator", "example"): _registration_example,
    ("validator", "boundary"): _registration_boundary,
    ("pricing", "example"): _pricing_example,
    ("pricing", "boundary"): _pricing_boundary,
    ("intervals", "example"): _interval_example,
    ("intervals", "boundary"): _interval_boundary,
}


def input_catalog(module: str, strategy: str) -> list[list]:
    """Return a fresh, ordered catalog; deduplicate with type-sensitive JSON."""
    if (module, strategy) not in _BUILDERS:
        raise ValueError("unknown catalog module or strategy")
    unique = {}
    for row in _BUILDERS[module, strategy]():
        key = json.dumps(row, ensure_ascii=True, allow_nan=False)
        unique.setdefault(key, list(row))
    return list(unique.values())


def prepare_cases(module: str, strategy: str, seed: int, budget: int) -> list[dict]:
    """Sample without replacement; smaller budgets are prefixes of the same 50."""
    if type(seed) is not int or type(budget) is not int or budget not in BUDGETS:
        raise ValueError("integer seed and budget of 10, 25 or 50 required")
    rows = input_catalog(module, strategy)
    if len(rows) < max(BUDGETS):
        raise ValueError("catalog too small for the planned budget")
    random.Random(seed).shuffle(rows)
    return [{"args": args, "expected": expected_outcome(module, args)}
            for args in rows[:budget]]
