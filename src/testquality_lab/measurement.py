"""Separate baseline structural coverage and suite execution measurements."""
from __future__ import annotations

import hashlib
import json
import statistics
import tempfile
import time
from pathlib import Path
from typing import Callable

import coverage

from ._mutation_worker import ENTRY_POINTS
from .mutation_runner import _canonical, _validate_cases, require_baseline

BENCHMARK = Path(__file__).resolve().parent / 'benchmark'


def _target(module: str, path: Path, source: str) -> Callable:
    namespace = {'__name__': '_tql_measurement_target'}
    exec(compile(source, str(path), 'exec'), namespace)
    return namespace[ENTRY_POINTS[module]]


def _invoke(target: Callable, args: list) -> dict:
    try:
        value = target(*args)
    except Exception as exc:
        cls = type(exc)
        name = cls.__name__ if cls.__module__ == 'builtins' else cls.__module__ + '.' + cls.__qualname__
        return {'kind': 'exception', 'type': name}
    if type(value) in (int, bool):
        return {'kind': 'return', 'value': value}
    return {'kind': 'unsupported_return', 'type': type(value).__name__}


def _check(actual: list[dict], cases: list[dict]) -> None:
    if _canonical(actual) != _canonical([case['expected'] for case in cases]):
        raise RuntimeError('Baseline outcome disagreement')


def _percentage(covered: int, total: int) -> float | None:
    return 100 * covered / total if total else None


def measure_suite(module: str, cases: list[dict]) -> dict:
    """Measure one trusted original suite; no mutations or input generation.

    Coverage includes loading the original module; timing excludes module loading,
    oracle evaluation and coverage, but includes the minimal outcome adapter.
    """
    args = _validate_cases(module, cases)
    path = BENCHMARK / (module + '.py')
    raw = path.read_bytes()
    source = raw.decode('utf-8-sig')
    require_baseline(module, source, cases)
    if coverage.Coverage.current() is not None:
        raise RuntimeError('Run baseline measurement outside another coverage session')
    cov = coverage.Coverage(branch=True, data_file=None, config_file=False,
                            include=[str(path)])
    cov.start()
    try:
        target = _target(module, path, source)
        actual = [_invoke(target, row) for row in args]
    finally:
        cov.stop()
    _check(actual, cases)
    with tempfile.TemporaryDirectory(prefix='tql-coverage-') as temp:
        report = Path(temp) / 'coverage.json'
        cov.json_report(morfs=[str(path)], outfile=str(report))
        files = json.loads(report.read_text(encoding='utf-8'))['files']
    if len(files) != 1:
        raise RuntimeError('Expected a report for one target file')
    detail = next(iter(files.values()))
    s = detail['summary']
    lc, lt = s['covered_lines'], s['num_statements']
    bc, bt = s['covered_branches'], s['num_branches']
    if not (0 <= lc <= lt and 0 <= bc <= bt):
        raise RuntimeError('Invalid coverage counts')
    # Fresh, uninstrumented target. One warm-up and five timed executions.
    target = _target(module, path, source)
    _check([_invoke(target, row) for row in args], cases)
    timings = []
    for _ in range(5):
        start = time.perf_counter_ns()
        actual = [_invoke(target, row) for row in args]
        timings.append(time.perf_counter_ns() - start)
        _check(actual, cases)
    if path.read_bytes() != raw:
        raise RuntimeError('Original source changed during measurement')
    return {
        'module': module, 'actual_input_count': len(args),
        'source_sha256': hashlib.sha256(raw).hexdigest(),
        'covered_statements': lc, 'total_statements': lt,
        'line_coverage': _percentage(lc, lt),
        'covered_branches': bc, 'total_branches': bt,
        'branch_coverage': _percentage(bc, bt),
        'executed_lines': detail['executed_lines'],
        'missing_lines': detail['missing_lines'],
        'executed_branches': detail['executed_branches'],
        'missing_branches': detail['missing_branches'],
        'duration_ns': timings, 'median_duration_ns': statistics.median(timings),
    }
