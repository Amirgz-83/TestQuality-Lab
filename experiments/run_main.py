"""Run the predefined TestQuality Lab main study on the primary computer."""
from __future__ import annotations

import argparse
import csv
import ctypes
import itertools
import json
import os
import platform
import random
import sys
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

# Reuse the validated pilot's serialization, process runner and version checks.
from run_pilot import (ROOT, VERSIONS, canonical, sha, write_json, git,
                       generate_mutants, select_mutants, _validate_cases,
                       measure_suite, execute_pair, version)

MODULES = ('validator', 'pricing', 'intervals')
STRATEGIES = ('example', 'boundary', 'property')
SEEDS = (101, 202, 303)
BUDGETS = (10, 25, 50)
ORDER_SEED = 4242
MUTANT_SEED = 4242
TIMEOUT = 5.0
EXPECTED_COUNTS = {'validator': 25, 'pricing': 27, 'intervals': 13}
PROTOCOL_HASH = 'd2fbc4a25422972ce8153848af61b0ef2769a943795289b51405cbf178ee3f02'
IMPLEMENTATION_HASHES = {
    'src/testquality_lab/__init__.py': '4fcfc1070347f0f6688d3ecf503c7e193d77649245519e24aef3ceb47906b631',
    'src/testquality_lab/_mutation_worker.py': '31af85fb696c889a186a96de858b0402bce3f95672f3a070baaedd160562cc28',
    'src/testquality_lab/benchmark/__init__.py': '3b01b1f266c328c07f1f1e537e3222587bee9f0f23edaf25ac0fd7c1d0bd85b2',
    'src/testquality_lab/benchmark/intervals.py': 'a6cb646f5ced16cffaab2593d25bf23ff232adfa5fd8d599274b644b7ec323f1',
    'src/testquality_lab/benchmark/pricing.py': '954567a1aa88ed198272c6007d152db59c7bd93bd93842abfc8ade43b51bcc5e',
    'src/testquality_lab/benchmark/validator.py': 'a15d8d9ea1edb23676c523ba52ff972364135ef8c3203b9cdfa4429bfa497cae',
    'src/testquality_lab/inputs.py': '742cd066a52add1457d9ca13cdeee30bca8c77e5c5555ea4958461b9624c7c0b',
    'src/testquality_lab/measurement.py': 'c2ebe148f55784daca88c7d9836b82c9bba02f9d5dbf87d434d46a6029fc1925',
    'src/testquality_lab/mutation_engine.py': '183180f85860ef8455ae2bffc9a66a71411fce7ce9170445d9514515d95aba1a',
    'src/testquality_lab/mutation_runner.py': 'eb18da3f1665e9c9cf48bb65aa8b07a05799106a9ec69bc7134058b9fae3626b',
    'src/testquality_lab/oracles.py': 'f1b0ae58e0881af34c12d707092cb04d74bc29051e3ce10b981d403bc534c79b',
    'src/testquality_lab/property_inputs.py': '482c91beae972e36883657eec5a173b729a041bffffb7d58133c7387945551b6',
    'experiments/run_pilot.py': '8977ebf981ba3ac4de863090d855074d32242c8d6ce0c3ea002175e1b239cd12',
}
OUTCOMES = ('KILLED', 'SURVIVED', 'TIMEOUT', 'ERROR', 'INVALID')
EVALUABLE = {'KILLED', 'SURVIVED'}


def normalized_hash(data: bytes) -> str:
    return sha(data.replace(b'\r\n', b'\n'))


def hardware() -> dict:
    """Record CPU and physical memory without serial numbers or host names."""
    cpu = platform.processor() or platform.machine()
    memory = None
    if sys.platform == 'win32':
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as key:
            cpu = winreg.QueryValueEx(key, 'ProcessorNameString')[0].strip()
        class MemoryStatus(ctypes.Structure):
            _fields_ = [('length', ctypes.c_uint32), ('load', ctypes.c_uint32)] + [
                (name, ctypes.c_uint64) for name in ('total_phys', 'avail_phys',
                    'total_page', 'avail_page', 'total_virtual', 'avail_virtual', 'avail_extended')]
        status = MemoryStatus()
        status.length = ctypes.sizeof(status)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            raise OSError('Could not read physical memory')
        memory = status.total_phys
    else:
        memory = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')
    if not cpu or not memory or not os.cpu_count():
        raise RuntimeError('Incomplete hardware metadata')
    return {'cpu_model': cpu, 'logical_cpus': os.cpu_count(), 'physical_memory_bytes': memory,
            'machine_architecture': platform.machine()}


def design() -> list[tuple]:
    return list(itertools.product(MODULES, STRATEGIES, SEEDS, BUDGETS))


def freeze(sources: dict, prepare) -> tuple[list, list, dict, list]:
    """Freeze all candidates and every suite before measuring any outcomes."""
    manifest, selected = [], {}
    for module in MODULES:
        candidates = generate_mutants(module, sources[module])
        chosen = select_mutants(candidates, limit=30, seed=MUTANT_SEED)
        if len(chosen) != EXPECTED_COUNTS[module]:
            raise RuntimeError(f'Unexpected candidate population for {module}: {len(chosen)}')
        selected[module] = chosen
        for mutant in candidates:
            row = asdict(mutant)
            row['main_selected'] = mutant in chosen
            row['selection_exclusion'] = ('' if mutant in chosen else
                                          mutant.exclusion_reason or 'Not sampled')
            manifest.append(row)
    conditions = design()
    random.Random(ORDER_SEED).shuffle(conditions)
    suites = []
    for module, strategy, seed, budget in conditions:
        started = time.perf_counter_ns()
        cases = prepare(module, strategy, seed, budget)
        preparation_ns = time.perf_counter_ns() - started
        if len(cases) != budget:
            raise RuntimeError(f'Input generation shortfall: {module}/{strategy}/{seed}/{budget}')
        _validate_cases(module, cases)
        suites.append({'suite_id': f'{module}-{strategy}-{seed}-{budget}', 'module': module,
                       'strategy': strategy, 'seed': seed, 'budget': budget, 'cases': cases,
                       'input_preparation_ns': preparation_ns,
                       'unique_inputs': len({canonical(c['args']) for c in cases})})
    lookup = {(s['module'], s['strategy'], s['seed'], s['budget']): s for s in suites}
    for module, strategy, seed in itertools.product(MODULES, STRATEGIES, SEEDS):
        largest = lookup[module, strategy, seed, 50]['cases']
        for budget in BUDGETS:
            if canonical(lookup[module, strategy, seed, budget]['cases']) != canonical(largest[:budget]):
                raise RuntimeError('Nested suite prefix mismatch')
    return suites, manifest, selected, [s['suite_id'] for s in suites]


def execution_order(suites, selected):
    ordered = sorted(suites, key=lambda s: s['suite_id'])
    rng = random.Random(ORDER_SEED)
    rng.shuffle(ordered)
    pairs = [(s, m) for s in sorted(suites, key=lambda s: s['suite_id'])
             for m in sorted(selected[s['module']], key=lambda m: m.mutant_id)]
    rng.shuffle(pairs)
    return ordered, pairs


def validate_records(suites, selected, records):
    """Require every planned pair exactly once and preserve attempt history."""
    expected = {(s['suite_id'], m.mutant_id): s['budget'] for s in suites
                for m in selected[s['module']]}
    final = {}
    for row in records:
        key = row['suite_id'], row['mutant_id']
        if key not in expected or key in final:
            raise RuntimeError('Unknown or duplicate pair')
        attempts = row['attempts']
        if len(attempts) not in (1, 2) or (len(attempts) == 2) != (attempts[0]['outcome'] == 'ERROR'):
            raise RuntimeError('Retry policy mismatch')
        for a in attempts:
            if a['outcome'] not in OUTCOMES or a['requested_input_count'] != expected[key]:
                raise RuntimeError('Invalid attempt metadata')
            if a['duration_ns'] < 0:
                raise RuntimeError('Negative runtime')
            if a['outcome'] in EVALUABLE:
                if a['executed_input_count'] != expected[key]:
                    raise RuntimeError('Incomplete evaluable execution')
                indices = a['mismatch_indices']
                if (bool(indices) != (a['outcome'] == 'KILLED') or
                    len(set(indices)) != len(indices) or any(not 0 <= i < expected[key] for i in indices)):
                    raise RuntimeError('Invalid mismatch indices')
        final[key] = attempts[-1]['outcome']
    if set(final) != set(expected):
        raise RuntimeError('Missing suite-mutant pairs')
    return final


def summarize(suites, selected, records):
    final = validate_records(suites, selected, records)
    rows, exclusions = [], []
    for module in MODULES:
        group = [s for s in suites if s['module'] == module]
        ids = {m.mutant_id for m in selected[module]}
        common = {m for m in ids if all(final[s['suite_id'], m] in EVALUABLE for s in group)}
        for m in sorted(ids - common):
            exclusions.append({'module': module, 'mutant_id': m, 'non_evaluable': [
                {'suite_id': s['suite_id'], 'outcome': final[s['suite_id'], m]} for s in group
                if final[s['suite_id'], m] not in EVALUABLE]})
        for s in group:
            sid = s['suite_id']
            counts = {status.lower(): sum(final[sid, m] == status for m in ids) for status in OUTCOMES}
            k = sum(final[sid, m] == 'KILLED' for m in common)
            rows.append({'suite_id': sid, 'module': module, 'strategy': s['strategy'], 'seed': s['seed'],
                         'budget': s['budget'], 'selected_mutants': len(ids), **counts,
                         'common_evaluable': len(common), 'common_killed': k,
                         'common_survived': len(common)-k,
                         'mutation_score': 100*k/len(common) if common else None})
    return rows, exclusions


def write_csv(path, fields, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)


def preflight():
    if git('branch', '--show-current') != 'main' or git('status', '--porcelain'):
        raise RuntimeError('Expected clean main branch')
    git('fetch', 'origin', 'main')
    head = git('rev-parse', 'HEAD')
    if head != git('rev-parse', 'FETCH_HEAD'):
        raise RuntimeError('Local and remote revisions differ')
    if sys.platform != 'win32' or sys.version_info[:3] != (3, 12, 2):
        raise RuntimeError('Primary main study requires Windows and Python 3.12.2')
    for package, expected in VERSIONS.items():
        if version(package) != expected:
            raise RuntimeError(f'Dependency mismatch: {package}')
    if normalized_hash((ROOT/'docs/EXPERIMENTAL_PROTOCOL.md').read_bytes()) != PROTOCOL_HASH:
        raise RuntimeError('Predefined protocol changed')
    for name, expected in IMPLEMENTATION_HASHES.items():
        if normalized_hash((ROOT/name).read_bytes()) != expected:
            raise RuntimeError(f'Previously verified implementation changed: {name}')
    return head


def campaign(output, head, prepare):
    bench = ROOT/'src/testquality_lab/benchmark'
    raw = {m: (bench/f'{m}.py').read_bytes() for m in MODULES}
    sources = {m: b.decode('utf-8-sig') for m, b in raw.items()}
    env = {'phase': 'MAIN', 'author': 'Amirhossein Goudarzi', 'source_commit': head,
           'created_utc': datetime.now(timezone.utc).isoformat(), 'python': platform.python_version(),
           'platform': platform.platform(), 'hardware': hardware(),
           'dependencies': {p: version(p) for p in VERSIONS}, 'seeds': SEEDS, 'budgets': BUDGETS,
           'mutation_seed': MUTANT_SEED, 'execution_order_seed': ORDER_SEED,
           'max_mutants_per_module': 30, 'timeout_seconds': TIMEOUT, 'warmups': 1, 'timing_repetitions': 5,
           'source_sha256': {m: sha(b) for m,b in raw.items()},
           'protocol_sha256': sha((ROOT/'docs/EXPERIMENTAL_PROTOCOL.md').read_bytes()),
           'protocol_normalized_sha256': PROTOCOL_HASH, 'pilot_included': False}
    write_json(output/'environment.json', env)
    suites, manifest, selected, preparation_order = freeze(sources, prepare)
    baseline_order, pairs = execution_order(suites, selected)
    if len(suites) != 81 or len(pairs) != 1755 or sum(s['budget'] for s,m in pairs) != 49725:
        raise RuntimeError('Unexpected main study matrix')
    write_json(output/'config.json', {**env, 'preparation_order': preparation_order,
        'baseline_order': [s['suite_id'] for s in baseline_order],
        'execution_order': [{'suite_id': s['suite_id'], 'mutant_id': m.mutant_id} for s,m in pairs]})
    write_json(output/'frozen_suites.json', suites)
    write_json(output/'mutant_manifest.json', manifest)
    suites = json.loads((output/'frozen_suites.json').read_text(encoding='utf-8'))
    frozen = {s['suite_id']: s for s in suites}
    write_csv(output/'suites.csv', ['suite_id','module','strategy','seed','requested_budget','actual_input_count',
                                   'unique_input_count','input_preparation_ns','source_commit'],
              [{**s,'requested_budget':s['budget'],'actual_input_count':len(s['cases']),
                'unique_input_count':s['unique_inputs'],'source_commit':head} for s in suites])
    write_csv(output/'mutants.csv', ['mutant_id','module','operator','source_location','source_fingerprint',
                                    'original_expression','replacement_expression','validation_status','exclusion_reason',
                                    'main_selected','selection_exclusion'],
              [{**r,'source_location':r['location']} for r in manifest])
    with (output/'inputs.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for s in suites:
            for i,case in enumerate(s['cases']):
                stream.write(canonical({'suite_id':s['suite_id'],'index':i,**case})+'\n')
    print(f'Frozen {len(suites)} suites and {len(pairs)} pairs', flush=True)
    measurements = []
    # Each measure_suite independently checks original behavior before measurement.
    with (output/'baseline_progress.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for original in baseline_order:
            s = frozen[original['suite_id']]
            result = measure_suite(s['module'], s['cases'])
            if result['actual_input_count'] != s['budget'] or result['source_sha256'] != env['source_sha256'][s['module']]:
                raise RuntimeError('Baseline provenance mismatch')
            row = {'suite_id':s['suite_id'],**result}
            measurements.append(row)
            stream.write(canonical(row)+'\n'); stream.flush()
            print(f'Baseline {len(measurements)}/81 {s["suite_id"]}: PASSED', flush=True)
    write_json(output/'baseline_measurements.json', measurements)
    write_csv(output/'coverage.csv', ['suite_id','covered_statements','total_statements','line_coverage',
                                     'covered_branches','total_branches','branch_coverage'], measurements)
    write_csv(output/'timing.csv', ['suite_id','repetition','duration_ns'],
              [{'suite_id':r['suite_id'],'repetition':i,'duration_ns':t} for r in measurements
               for i,t in enumerate(r['duration_ns'],1)])
    records = []
    started = time.perf_counter_ns()
    with (output/'mutation_runs.jsonl').open('x', encoding='utf-8', newline='\n') as stream:
        for s, mutant in pairs:
            s = frozen[s['suite_id']]
            attempts = execute_pair(mutant, sources[s['module']], s['cases'])
            row = {'suite_id':s['suite_id'],'mutant_id':mutant.mutant_id,'operator':mutant.operator,'attempts':attempts}
            records.append(row)
            stream.write(canonical(row)+'\n'); stream.flush()
            if len(records) % 25 == 0 or len(records) == len(pairs):
                print(f'Mutation pairs: {len(records)}/{len(pairs)}', flush=True)
    duration = time.perf_counter_ns() - started
    rows, exclusions = summarize(suites, selected, records)
    write_csv(output/'mutation_results.csv', ['suite_id','mutant_id','outcome','duration_ns','attempt',
                                              'diagnostic_message','requested_input_count','executed_input_count'],
              [{**a,'suite_id':r['suite_id'],'mutant_id':r['mutant_id'],'attempt':i}
               for r in records for i,a in enumerate(r['attempts'],1)])
    write_csv(output/'main_summary.csv', list(rows[0]), rows)
    write_json(output/'common_set_exclusions.json', exclusions)
    if (any((bench/f'{m}.py').read_bytes() != b for m,b in raw.items()) or
        sha((ROOT/'docs/EXPERIMENTAL_PROTOCOL.md').read_bytes()) != env['protocol_sha256'] or
        git('rev-parse','HEAD') != head or git('status','--porcelain')):
        raise RuntimeError('Repository integrity changed')
    unresolved = sum(r['attempts'][-1]['outcome'] not in EVALUABLE for r in records)
    write_json(output/'completion.json', {'phase':'MAIN','status':'REVIEW_REQUIRED','source_commit':head,
        'baseline_suites':len(measurements),'completed_pairs':len(records),'unresolved_pairs':unresolved,
        'mutation_campaign_duration_ns':duration,'main_experiment':True,'pilot_included':False,
        'file_sha256':{p.name:sha(p.read_bytes()) for p in sorted(output.iterdir()) if p.is_file()}})
    print(f'Main pairs: {len(records)}; unresolved: {unresolved}')
    print('MAIN EXPERIMENT COMPLETE; REVIEW REQUIRED.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New evidence directory outside repository')
    args = parser.parse_args()
    head = preflight()
    from testquality_lab.property_inputs import prepare_suite
    output = args.output.resolve()
    if output == ROOT or ROOT in output.parents or output.exists():
        raise RuntimeError('Output must be a new directory outside repository')
    output.mkdir(parents=True, exist_ok=False)
    print(f'Main evidence directory: {output}', flush=True)
    try:
        campaign(output, head, prepare_suite)
    except BaseException as exc:
        # Preserve partial evidence; never overwrite an existing run or silently retry it.
        write_json(output/'failure.json', {'phase':'MAIN','status':'FAILED','error':type(exc).__name__,
                                           'message':str(exc),'source_commit':head})
        raise


if __name__ == '__main__':
    main()
