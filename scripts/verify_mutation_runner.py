"""Run controlled engineering fixtures; not pilot or main research data."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from testquality_lab.mutation_engine import generate_mutants
from testquality_lab.mutation_runner import require_baseline, run_mutant
from testquality_lab.oracles import expected_outcome


def main() -> None:
    benchmark = ROOT / "src/testquality_lab/benchmark"
    before = {p: p.read_bytes() for p in benchmark.glob("*.py")}
    rows = {"validator": [(18, "abc", "pass1234"), (30, "abc", "pass1234")],
            "pricing": [(100, 10, True)],
            "intervals": [("2024-01-01", "2024-01-02", "2024-01-02", "2024-01-03")]}
    sources, suites = {}, {}
    for module, args_list in rows.items():
        sources[module] = (benchmark / (module + ".py")).read_text(encoding="utf-8")
        suites[module] = [{"args": list(args), "expected": expected_outcome(module, args)} for args in args_list]
        require_baseline(module, sources[module], suites[module])
        print(f"{module}: baseline agreement PASSED")
    source = sources["validator"]
    line = next(i for i, text in enumerate(source.splitlines(), 1) if "if age < 18" in text)
    mutant = next(m for m in generate_mutants("validator", source)
                  if m.operator == "boundary" and m.location.startswith(f"{line}:") and m.original_expression == "Lt()")
    for expected, cases in (("KILLED", suites["validator"][:1]), ("SURVIVED", suites["validator"][1:])):
        require_baseline("validator", source, cases)
        result = run_mutant(mutant, source, cases)
        if result.outcome != expected:
            raise RuntimeError(f"Expected {expected}, observed {result.outcome}")
        print(f"Known boundary mutant: {result.outcome} (engineering fixture)")
    if any(p.read_bytes() != data for p, data in before.items()):
        raise RuntimeError("Original benchmark changed")
    print("Original benchmark integrity: PASSED")
    print("MUTATION RUNNER VERIFICATION: PASSED")
    print("No pilot or main experimental data collected.")


if __name__ == "__main__":
    main()
