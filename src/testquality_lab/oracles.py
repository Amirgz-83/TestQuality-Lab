"""Specification-derived reference behavior, independent of benchmark code."""

from datetime import date
from fractions import Fraction
import re


def registration_oracle(age: int, username: str, password: str) -> bool:
    """Evaluate the registration contract using explicit ASCII patterns."""
    if not isinstance(age, int) or isinstance(age, bool):
        raise TypeError("age must be an integer, not bool")
    if not isinstance(username, str) or not isinstance(password, str):
        raise TypeError("text arguments must be strings")
    return (
        age in range(18, 66)
        and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{2,15}", username) is not None
        and re.fullmatch(r"[ -~]{8,32}", password) is not None
        and re.search(r"[A-Za-z]", password) is not None
        and re.search(r"[0-9]", password) is not None
    )


# Explicit payable percentage for each quantity, indexed by membership.
_PAYABLE = ((100, 95),) * 4 + ((95, 90),) * 5 + ((90, 85),) * 91


def pricing_oracle(unit_price_cents: int, quantity: int, member: bool) -> int:
    """Evaluate the pricing contract with a lookup table and exact fractions."""
    for value in (unit_price_cents, quantity):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("price and quantity must be integers, not bool")
    if not isinstance(member, bool):
        raise TypeError("member must be bool")
    if unit_price_cents not in range(100_001) or quantity not in range(1, 101):
        raise ValueError("input outside contract domain")
    payable = Fraction(_PAYABLE[quantity - 1][int(member)], 100)
    return int(payable * quantity * unit_price_cents)


def _ordinal(text: str) -> int:
    parts = text.split("-")
    if len(parts) != 3 or tuple(map(len, parts)) != (4, 2, 2):
        raise ValueError("date format")
    if not all(part.isascii() and part.isdecimal() for part in parts):
        raise ValueError("ASCII decimal dates only")
    year, month, day = map(int, parts)
    if year not in range(2000, 2100):
        raise ValueError("date outside domain")
    return date(year, month, day).toordinal()


def interval_oracle(start_a: str, end_a: str, start_b: str, end_b: str) -> int:
    """Count common calendar dates by intersection of explicit ordinal sets."""
    values = (start_a, end_a, start_b, end_b)
    if not all(isinstance(value, str) for value in values):
        raise TypeError("date arguments must be strings")
    a, b, c, d = map(_ordinal, values)
    if a > b or c > d:
        raise ValueError("reversed interval")
    return len(set(range(a, b + 1)).intersection(range(c, d + 1)))


_ORACLES = {
    "validator": registration_oracle,
    "pricing": pricing_oracle,
    "intervals": interval_oracle,
}


def expected_outcome(module: str, args: list | tuple) -> dict:
    """Encode expected returns or contract exceptions for frozen input cases.

    Unknown module names, wrong case arity, and invalid container types are
    harness errors, not expected target exceptions.
    """
    oracle = _ORACLES[module]
    arity = 4 if module == "intervals" else 3
    if not isinstance(args, (list, tuple)) or len(args) != arity:
        raise ValueError("invalid case argument container or arity")
    try:
        value = oracle(*args)
    except (TypeError, ValueError) as exc:
        return {"kind": "exception", "type": type(exc).__name__}
    return {"kind": "return", "value": value}
