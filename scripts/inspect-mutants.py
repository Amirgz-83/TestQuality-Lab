"""Report candidate counts without executing mutants or altering source files."""
import json
import sys
from collections import Counter
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from testquality_lab.mutation_engine import generate_mutants, select_mutants


def main():
    total = 0
    for name in ('validator', 'pricing', 'intervals'):
        path = ROOT / 'src' / 'testquality_lab' / 'benchmark' / (name + '.py')
        mutants = generate_mutants(name, path.read_text(encoding='utf-8'))
        counts = Counter(m.validation_status for m in mutants)
        selected = select_mutants(mutants)
        total += len(selected)
        print(f'{name}: {len(mutants)} candidates; {dict(counts)}; {len(selected)} provisionally selected')
        print('  operator counts:', dict(sorted(Counter(m.operator for m in mutants).items())))
        if not selected:
            raise RuntimeError(f'No eligible candidates: {name}')
        # The manifest is not frozen until the pilot protocol is finalized.
        if len(sys.argv) == 2:
            output = Path(sys.argv[1])
            output.mkdir(parents=True, exist_ok=True)
            selection = {m.mutant_id for m in selected}
            rows = []
            for m in mutants:
                row = asdict(m)
                row.pop('source')
                row['provisionally_selected'] = m.mutant_id in selection
                rows.append(row)
            target = output / (name + '-candidates.json')
            with target.open('x', encoding='utf-8') as stream:
                json.dump(rows, stream, indent=2, ensure_ascii=False)
                stream.write('\n')
    print(f'Total provisionally selected: {total}')
    print('CANDIDATE GENERATION: PASSED')


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('Usage: inspect-mutants.py [new-output-directory]')
    main()
