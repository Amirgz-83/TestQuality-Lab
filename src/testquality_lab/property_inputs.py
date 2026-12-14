"""Seeded Hypothesis input preparation, independent of benchmark execution."""
from datetime import date, timedelta
from string import ascii_letters, digits

from hypothesis import Phase, given, seed as hypothesis_seed, settings
from hypothesis import strategies as st

from .inputs import BUDGETS, CATALOG_STRATEGIES, MODULES, prepare_cases
from .oracles import expected_outcome

STRATEGIES = (*CATALOG_STRATEGIES, "property")


def registration_inputs():
    valid_name = st.tuples(st.sampled_from(tuple(ascii_letters)),
                           st.text(ascii_letters + digits + "_", min_size=2, max_size=15)).map("".join)
    valid_password = st.tuples(st.sampled_from(tuple(ascii_letters)),
                               st.sampled_from(tuple(digits)),
                               st.text("".join(map(chr, range(32, 127))), min_size=6, max_size=30)).map("".join)
    # Include correctly typed valid and invalid values, and explicit wrong types.
    valid = st.tuples(st.integers(18, 65), valid_name, valid_password)
    mixed = st.tuples(st.one_of(st.integers(0, 90), st.booleans(), st.none()),
                      st.one_of(valid_name, st.text(ascii_letters + digits + "_-é ", max_size=20), st.none()),
                      st.one_of(valid_password, st.text(ascii_letters + digits + "!é\n ", max_size=36), st.none()))
    return st.one_of(valid, mixed)


def pricing_inputs():
    valid = st.tuples(st.integers(0, 100_000), st.integers(1, 100), st.booleans())
    mixed = st.tuples(st.one_of(st.integers(-10, 100_010), st.booleans(), st.none()),
                      st.one_of(st.integers(-2, 102), st.booleans(), st.none()),
                      st.one_of(st.booleans(), st.integers(0, 1), st.none()))
    return st.one_of(valid, mixed)


@st.composite
def _related_intervals(draw):
    anchor = draw(st.dates(min_value=date(2000, 2, 1), max_value=date(2099, 11, 30)))
    a = draw(st.integers(-20, 20))
    b = draw(st.integers(-20, 20))
    n = draw(st.integers(0, 10))
    m = draw(st.integers(0, 10))
    return tuple((anchor + timedelta(days=x)).isoformat() for x in (a, a+n, b, b+m))


def interval_inputs():
    good = _related_intervals()
    # Replace a single date by an explicitly invalid or wrongly typed value.
    bad_date = st.sampled_from(("1999-12-31", "2100-01-01", "2023-02-29",
                               "2024-02-30", "2024-1-01", "2024/01/01", "", None, 2024))
    def replace_one(values):
        row, pos, bad = values
        result = list(row)
        result[pos] = bad
        return tuple(result)
    invalid = st.tuples(good, st.integers(0, 3), bad_date).map(replace_one)
    reversed_a = good.map(lambda row: (row[1], row[0], row[2], row[3]))
    return st.one_of(good, invalid, reversed_a)


_BUILDERS = {"validator": registration_inputs, "pricing": pricing_inputs,
             "intervals": interval_inputs}


def prepare_property_cases(module: str, seed: int, budget: int) -> list[dict]:
    """Collect 50 inputs first; evaluate only the shared oracle after generation."""
    if module not in MODULES or type(seed) is not int or type(budget) is not int or budget not in BUDGETS:
        raise ValueError("unknown module or invalid seed or budget")
    rows = []

    @hypothesis_seed(seed)
    @settings(max_examples=50, phases=(Phase.generate,), database=None,
              deadline=None, derandomize=False)
    @given(args=_BUILDERS[module]())
    def collect(args):
        rows.append(list(args))

    collect()
    if len(rows) != 50:
        raise RuntimeError(f"generation count {len(rows)} != 50 for {module}, seed {seed}")
    return [{"args": args, "expected": expected_outcome(module, args)} for args in rows[:budget]]


def prepare_suite(module: str, strategy: str, seed: int, budget: int) -> list[dict]:
    """Common entry point for all research input selection strategies."""
    if strategy == "property":
        return prepare_property_cases(module, seed, budget)
    return prepare_cases(module, strategy, seed, budget)
