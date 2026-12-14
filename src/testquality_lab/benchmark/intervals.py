"""M03: Inclusive overlap of strictly formatted Gregorian date intervals."""

from datetime import date
import re


def _parse_date(value: str) -> date:
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value) is None:
        raise ValueError("date must have exact ASCII YYYY-MM-DD format")
    parsed = date.fromisoformat(value)
    if parsed.year < 2000 or parsed.year > 2099:
        raise ValueError("date outside supported range")
    return parsed


def overlap_days(start_a: str, end_a: str, start_b: str, end_b: str) -> int:
    """Return the number of shared calendar dates, including both endpoints."""
    if not all(isinstance(value, str) for value in (start_a, end_a, start_b, end_b)):
        raise TypeError("all date arguments must be strings")

    a_start, a_end = _parse_date(start_a), _parse_date(end_a)
    b_start, b_end = _parse_date(start_b), _parse_date(end_b)
    if a_start > a_end or b_start > b_end:
        raise ValueError("interval start must not follow its end")

    start = max(a_start, b_start)
    end = min(a_end, b_end)
    if start > end:
        return 0
    return (end - start).days + 1
