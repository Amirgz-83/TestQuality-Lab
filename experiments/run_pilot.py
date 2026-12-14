"""Execute a small, separately labelled TestQuality Lab pilot.

Only trusted benchmark sources are executed. No main-campaign mode is provided.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import random
import time
import subprocess
import sys
from dataclasses import asdict
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from testquality_lab.mutation_engine import generate_mutants, select_mutants
from testquality_lab.mutation_runner import run_mutant, _validate_cases
from testquality_lab.measurement import measure_suite

MODULES = ('validator',)
STRATEGIES = ('example', 'boundary', 'property')
LIMITS = {'validator': 5}
SEED, BUDGET, MUTANT_SEED, TIMEOUT = 991, 10, 4242, 5.0
VERSIONS = {'hypothesis': '6.135.20', 'sortedcontainers': '2.4.0',
            'attrs': '26.1.0', 'coverage': '7.13.3'}


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(',', ':'))


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, value) -> None:
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2, ensure_ascii=True, allow_nan=False, sort_keys=True)
        f.write('\n')


def git(*args: str) -> str:
    return subprocess.check_output(['git', *args], cwd=ROOT, encoding='utf-8').strip()


def preflight() -> str:
    if git('branch', '--show-current') != 'main' or git('status', '--porcelain'):
        raise RuntimeError('Expected clean main branch; commit and push controller first')
    git('fetch', 'origin', 'main')
    head = git('rev-parse', 'HEAD')
    if head != git('rev-parse', 'FETCH_HEAD'):
        raise RuntimeError('Local and remote revisions differ')
    if sys.version_info[:3] != (3, 12, 2):
        raise RuntimeError('Primary pilot requires Python 3.12.2')
    for package, expected in VERSIONS.items():
        if version(package) != expected:
            raise RuntimeError(f'Dependency mismatch: {package}')
    return head


def freeze(sources: dict[str, str], prepare) -> tuple[list, list, dict]:
    """Prepare all inputs and candidates before any baseline or mutant runs."""
    suites, manifest, selected = [], [], {}
    for module in MODULES:
        candidates = generate_mutants(module, sources[module])
        # Sample only from the same provisional main pool, without outcomes.
        pool = select_mutants(candidates, limit=30, seed=MUTANT_SEED)
        chosen = select_mutants(pool, limit=LIMITS[module], seed=MUTANT_SEED)
        if len(chosen) != LIMITS[module]:
            raise RuntimeError(f'Insufficient candidates for {module}')
        selected[module] = chosen
        for mutant in candidates:
            row = asdict(mutant)
            row['pilot_selected'] = mutant in chosen
            row['provisional_main_pool'] = mutant in pool
            manifest.append(row)
        for strategy in STRATEGIES:
            started = time.perf_counter_ns()
            cases = prepare(module, strategy, SEED, BUDGET)
            preparation_ns = time.perf_counter_ns() - started
            if len(cases) != BUDGET:
                raise RuntimeError('Pilot input count mismatch')
            _validate_cases(module, cases)
            suites.append({'suite_id': f'{module}-{strategy}-{SEED}-{BUDGET}',
                           'module': module, 'strategy': strategy, 'seed': SEED,
                           'budget': BUDGET, 'cases': cases,
                           'input_preparation_ns': preparation_ns,
                           'unique_inputs': len({canonical(c['args']) for c in cases})})
    return suites, manifest, selected


def execution_order(suites: list, selected: dict) -> tuple[list, list]:
    """Randomize baseline and pair order reproducibly, independent of outcomes."""
    ordered = sorted(suites, key=lambda suite: suite['suite_id'])
    rng = random.Random(SEED)
    rng.shuffle(ordered)
    pairs = [(s, m) for s in sorted(suites, key=lambda suite: suite['suite_id'])
             for m in sorted(selected[s['module']], key=lambda mutant: mutant.mutant_id)]
    rng.shuffle(pairs)
    return ordered, pairs


def execute_pair(mutant, source: str, cases: list, runner=run_mutant) -> list[dict]:
    """One retry only for infrastructure ERROR; preserve both attempts."""
    attempts = [asdict(runner(mutant, source, cases, timeout=TIMEOUT))]
    if attempts[0]['outcome'] == 'ERROR':
        attempts.append(asdict(runner(mutant, source, cases, timeout=TIMEOUT)))
    return attempts


def summarize(suites: list, records: list) -> list[dict]:
    """Descriptive pilot counts; compare a common evaluable set per module."""
    evaluable = {'KILLED', 'SURVIVED'}
    rows = []
    for module in MODULES:
        grouped = {s['suite_id']: {} for s in suites if s['module'] == module}
        for record in records:
            if record['suite_id'] in grouped:
                values = grouped[record['suite_id']]
                if record['mutant_id'] in values:
                    raise RuntimeError('Duplicate suite-mutant record')
                values[record['mutant_id']] = record['attempts'][-1]['outcome']
        sets = [{m for m, status in r.items() if status in evaluable} for r in grouped.values()]
        common = set.intersection(*sets) if sets else set()
        for suite_id, values in grouped.items():
            k = sum(values[m] == 'KILLED' for m in common)
            row = {'suite_id': suite_id, 'module': module, 'common_evaluable': len(common),
                   'common_killed': k, 'common_survived': len(common)-k,
                   'pilot_score': 100*k/len(common) if common else None}
            row.update({status.lower(): sum(v == status for v in values.values())
                        for status in ('KILLED', 'SURVIVED', 'TIMEOUT', 'ERROR', 'INVALID')})
            rows.append(row)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='New directory outside repository (default: sibling pilot folder)')
    args = parser.parse_args()
    head = preflight()
    from testquality_lab.property_inputs import prepare_suite
    output = (args.output or ROOT.parent / 'TestQuality-Lab-Pilot' / head[:7]).resolve()
    if output == ROOT or ROOT in output.parents:
        raise RuntimeError('Pilot output must be outside the repository until reviewed')
    if output.exists():
        raise FileExistsError(f'Will not overwrite: {output}')
    bench = ROOT / 'src' / 'testquality_lab' / 'benchmark'
    raw = {m: (bench / f'{m}.py').read_bytes() for m in MODULES}
    sources = {m: data.decode('utf-8-sig') for m, data in raw.items()}
    suites, manifest, selected = freeze(sources, prepare_suite)
    baseline_order, order = execution_order(suites, selected)
    if len(suites) != 3 or len(order) != 15:
        raise RuntimeError('Unexpected pilot design size')
    output.mkdir(parents=True, exist_ok=False)
    print(f'Pilot evidence directory: {output}', flush=True)
    write_json(output/'config.json', {'phase': 'PILOT', 'author': 'Amirhossein Goudarzi',
        'source_commit': head, 'created_utc': datetime.now(timezone.utc).isoformat(),
        'python': platform.python_version(), 'platform': platform.platform(),
        'dependencies': {p: version(p) for p in VERSIONS}, 'seed': SEED, 'budget': BUDGET,
        'mutation_seed': MUTANT_SEED, 'pilot_limits': LIMITS, 'timeout_seconds': TIMEOUT,
        'execution_order_seed': SEED,
        'baseline_order': [s['suite_id'] for s in baseline_order],
        'source_sha256': {m: sha(data) for m, data in raw.items()},
        'protocol_sha256': sha((ROOT/'docs/EXPERIMENTAL_PROTOCOL.md').read_bytes()),
        'execution_order': [{'suite_id': s['suite_id'], 'mutant_id': m.mutant_id} for s,m in order]})
    write_json(output/'frozen_suites.json', suites)
    write_json(output/'mutant_manifest.json', manifest)
    # Read persisted inputs back rather than regenerating them.
    suites = json.loads((output/'frozen_suites.json').read_text(encoding='utf-8'))
    frozen = {s['suite_id']: s for s in suites}
    measurements = []
    for original in baseline_order:
        s = frozen[original['suite_id']]
        result = measure_suite(s['module'], s['cases'])
        measurements.append({'suite_id': s['suite_id'], **result})
        print(f"Baseline {s['suite_id']}: PASSED", flush=True)
    write_json(output/'baseline_measurements.json', measurements)
    records = []
    campaign_started = time.perf_counter_ns()
    with (output/'mutation_runs.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for s, mutant in order:
            s = frozen[s['suite_id']]
            attempts = execute_pair(mutant, sources[s['module']], s['cases'])
            row = {'suite_id': s['suite_id'], 'mutant_id': mutant.mutant_id, 'operator': mutant.operator,
                   'attempts': attempts}
            records.append(row)
            stream.write(canonical(row)+'\n')
            stream.flush()
            print(f"{len(records)}/15 {s['suite_id']} {mutant.mutant_id[:12]} {attempts[-1]['outcome']}", flush=True)
    campaign_duration_ns = time.perf_counter_ns() - campaign_started
    rows = summarize(suites, records)
    with (output/'pilot_summary.csv').open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    if any((bench/f'{m}.py').read_bytes() != data for m,data in raw.items()) or git('rev-parse','HEAD') != head or git('status','--porcelain'):
        raise RuntimeError('Repository integrity changed; review incomplete pilot')
    unresolved = sum(r['attempts'][-1]['outcome'] not in ('KILLED','SURVIVED') for r in records)
    write_json(output/'completion.json', {'phase': 'PILOT', 'completed_pairs': len(records),
        'baseline_suites': len(measurements), 'unresolved_pairs': unresolved,
        'mutation_campaign_duration_ns': campaign_duration_ns,
        'main_experiment': False, 'status': 'REVIEW_REQUIRED',
        'file_sha256': {p.name: sha(p.read_bytes()) for p in sorted(output.iterdir()) if p.is_file()}})
    print(f'Pilot pairs: {len(records)}; unresolved: {unresolved}')
    print('PILOT EXECUTION COMPLETE; REVIEW REQUIRED. No main results collected.')


if __name__ == '__main__':
    main()
