"""Reproducible development verification for TestQuality Lab."""

import os
import platform
import subprocess
import sys
from pathlib import Path
from importlib.metadata import version

ROOT = Path(__file__).resolve().parents[1]


def main():
    print("Python:", platform.python_version(), flush=True)
    print("Platform:", platform.platform(), flush=True)

    expected_versions = {
        "hypothesis": "6.135.20",
        "sortedcontainers": "2.4.0",
        "attrs": "26.1.0",
    }

    for name, expected in expected_versions.items():
        actual = version(name)
        print(f"{name}: {actual}", flush=True)
        if actual != expected:
            raise RuntimeError(f"Dependency mismatch: {name}")

    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")

    subprocess.run(
        [sys.executable, "-m", "pip", "check"],
        cwd=ROOT,
        check=True,
    )

    for pattern in ("test_*.py", "smoke_core.py"):
        subprocess.run(
            [
                sys.executable,
                "-m",
                "unittest",
                "discover",
                "-s",
                "tests",
                "-p",
                pattern,
                "-v",
            ],
            cwd=ROOT,
            env=env,
            check=True,
        )

    sys.path.insert(0, str(ROOT / "src"))

    from testquality_lab.inputs import MODULES, BUDGETS
    from testquality_lab.property_inputs import (
        STRATEGIES,
        prepare_suite,
    )

    counts = dict.fromkeys(STRATEGIES, 0)

    for module in MODULES:
        for strategy in STRATEGIES:
            for seed in (101, 202, 303):
                largest = prepare_suite(
                    module, strategy, seed, 50
                )

                for budget in BUDGETS:
                    suite = prepare_suite(
                        module, strategy, seed, budget
                    )

                    if len(suite) != budget:
                        raise RuntimeError(
                            "Input budget mismatch"
                        )

                    if suite != largest[:budget]:
                        raise RuntimeError(
                            "Nested budget mismatch"
                        )

                    counts[strategy] += 1

    print("\nExperimental matrix:")

    for strategy, count in counts.items():
        print(f"{strategy}: {count}")

    total = sum(counts.values())

    if total != 81 or any(
        count != 27 for count in counts.values()
    ):
        raise RuntimeError(
            "Experimental matrix mismatch"
        )

    print(f"Verified suite conditions: {total}")
    print("DEVELOPMENT VERIFICATION: PASSED")


if __name__ == "__main__":
    main()
