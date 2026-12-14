"""Bounded, isolated execution of frozen suites on trusted benchmark code."""
from __future__ import annotations

import ast
import hashlib
import json
import math
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from .mutation_engine import Mutant
from .oracles import expected_outcome

Outcome = Literal["KILLED", "SURVIVED", "TIMEOUT", "ERROR", "INVALID"]
_WORKER = Path(__file__).with_name("_mutation_worker.py").resolve()
_ARITY = {"validator": 3, "pricing": 3, "intervals": 4}


@dataclass(frozen=True)
class RunResult:
    outcome: Outcome
    duration_ns: int
    requested_input_count: int
    executed_input_count: int | None
    mismatch_indices: tuple[int, ...] = ()
    diagnostic_message: str = ""


def _canonical(value: object) -> str:
    # JSON distinguishes True from 1, unlike ordinary Python equality.
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(",", ":"))


def _validate_cases(module: str, cases: list[dict]) -> list[list]:
    if module not in _ARITY or not isinstance(cases, list) or not cases:
        raise ValueError("Unknown module or empty/invalid suite")
    args_list = []
    for case in cases:
        if not isinstance(case, dict) or set(case) != {"args", "expected"}:
            raise ValueError("Invalid frozen case schema")
        args = case["args"]
        if not isinstance(args, list) or len(args) != _ARITY[module]:
            raise ValueError("Invalid frozen case arguments")
        if any(type(arg) not in (str, int, bool, float, type(None)) for arg in args):
            raise ValueError("Only scalar JSON inputs are supported")
        if _canonical(case["expected"]) != _canonical(expected_outcome(module, args)):
            raise ValueError("Frozen expected outcome disagrees with the oracle")
        args_list.append(args)
    return args_list


def _valid_actual(value: object) -> bool:
    if not isinstance(value, dict):
        return False
    if value.get("kind") == "return":
        return set(value) == {"kind", "value"} and type(value["value"]) in (bool, int)
    return (value.get("kind") in ("exception", "unsupported_return")
            and set(value) == {"kind", "type"}
            and isinstance(value["type"], str) and bool(value["type"]))


def evaluate_source(module: str, source: str, cases: list[dict], *, timeout: float = 5.0) -> RunResult:
    """Run every frozen case in one child process; never infer partial counts.

    SURVIVED on the original source means baseline agreement, not a mutant result.
    Only trusted local source is supported; process isolation is not a sandbox.
    """
    if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Timeout must be a positive finite number")
    args = _validate_cases(module, cases)
    count = len(args)
    request = _canonical({"module": module, "source": source, "args": args})
    started = time.perf_counter_ns()

    def result(status: Outcome, executed: int | None = None, mismatches: tuple[int, ...] = (), message: str = "") -> RunResult:
        return RunResult(status, time.perf_counter_ns() - started, count, executed, mismatches, message)

    try:
        compile(source, module + ".py", "exec")
    except (SyntaxError, ValueError, TypeError, OverflowError) as exc:
        return result("INVALID", 0, message=str(exc))
    try:
        with tempfile.TemporaryDirectory(prefix="tql-mutant-") as directory:
            proc = subprocess.run([sys.executable, "-I", str(_WORKER)], input=request,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  encoding="utf-8", errors="replace", cwd=directory,
                                  timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return result("TIMEOUT", message=f"Child exceeded {timeout:g}s; completed input count unknown")
    except OSError as exc:
        return result("ERROR", message=f"Process infrastructure: {exc}")
    if proc.returncode != 0:
        return result("ERROR", message=f"Worker exit {proc.returncode}: {proc.stderr.strip()[-1000:]}")
    try:
        reply = json.loads(proc.stdout)
        if not isinstance(reply, dict) or set(reply) != {"outcomes"}:
            raise ValueError("Invalid worker response")
        outcomes = reply["outcomes"]
        if not isinstance(outcomes, list) or len(outcomes) != count or not all(map(_valid_actual, outcomes)):
            raise ValueError("Invalid outcome count or schema")
    except (ValueError, TypeError) as exc:
        return result("ERROR", message=f"Worker protocol: {exc}")
    mismatches = tuple(i for i, actual in enumerate(outcomes)
                       if _canonical(actual) != _canonical(cases[i]["expected"]))
    return result("KILLED" if mismatches else "SURVIVED", count, mismatches)


def require_baseline(module: str, source: str, cases: list[dict], *, timeout: float = 5.0) -> RunResult:
    """Abort a campaign when original behavior is not fully verified."""
    run = evaluate_source(module, source, cases, timeout=timeout)
    if run.outcome != "SURVIVED":
        raise RuntimeError(f"Baseline failed for {module}: {run.outcome}; {run.diagnostic_message}; mismatches={run.mismatch_indices}")
    return run


def run_mutant(mutant: Mutant, original_source: str, cases: list[dict], *, timeout: float = 5.0) -> RunResult:
    """Evaluate an eligible candidate against its own source revision.

    Call require_baseline once per frozen suite before running its candidates.
    Invalid, duplicate and equivalent candidates must not enter the campaign.
    """
    if mutant.validation_status != "ELIGIBLE" or mutant.source is None:
        raise ValueError("Only eligible, materialized mutants may execute")
    normalized = original_source.replace("\r\n", "\n").replace("\r", "\n")
    fingerprint = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    if fingerprint != mutant.source_fingerprint:
        raise ValueError("Mutant belongs to a different original source revision")
    try:
        canonical = ast.dump(ast.parse(mutant.source), include_attributes=False)
    except SyntaxError as exc:
        raise ValueError("Mutant source cannot be parsed") from exc
    if hashlib.sha256(canonical.encode("utf-8")).hexdigest() != mutant.mutant_fingerprint:
        raise ValueError("Mutant source fingerprint mismatch")
    return evaluate_source(mutant.module, mutant.source, cases, timeout=timeout)
