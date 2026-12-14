"""Validate TestQuality Lab main-001 evidence against the trusted benchmark.

Run with Python 3.12+; no third-party dependencies. Does not change raw data.
"""
from __future__ import annotations
import argparse
import ast
import csv
import hashlib
import io
import itertools
import json
import random
import statistics
import sys
import zipfile
from collections import Counter
from pathlib import Path

MODULES = {'validator': 'validate_registration', 'pricing': 'calculate_total', 'intervals': 'overlap_days'}
STRATEGIES = ('example', 'boundary', 'property')
SEEDS = (101, 202, 303)
BUDGETS = (10, 25, 50)
COUNTS = {'validator': 25, 'pricing': 27, 'intervals': 13}
FILES = {'baseline_measurements.json','baseline_progress.jsonl','common_set_exclusions.json','config.json','coverage.csv','environment.json','frozen_suites.json','inputs.jsonl','main_summary.csv','mutant_manifest.json','mutants.csv','mutation_results.csv','mutation_runs.jsonl','suites.csv','timing.csv','completion.json'}
COMMIT = '19e807acc8c589b916be9532873654184cb0beb1'

def check(condition, label):
    if not condition:
        raise ValueError(label)

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def target(source, module):
    namespace = {'__name__': '_tql_audit'}
    exec(compile(source, module+'.py', 'exec'), namespace)
    return namespace[MODULES[module]]

def outcome(fn, args):
    try:
        value = fn(*args)
    except Exception as e:
        return {'kind': 'exception', 'type': type(e).__name__}
    if type(value) in (bool, int):
        return {'kind': 'return', 'value': value}
    return {'kind': 'unsupported_return', 'type': type(value).__name__}

def load(path):
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if not n.endswith('/')]
        check(len(names)==len(FILES) and set(names)=={'main-001/'+f for f in FILES}, 'Unexpected archive members')
        return {f:z.read('main-001/'+f) for f in FILES}

def audit(raw, root):
    sys.path.insert(0, str(root/'src'))
    from testquality_lab.oracles import expected_outcome
    from testquality_lab.mutation_engine import generate_mutants
    def j(n): return json.loads(raw[n])
    def jl(n): return [json.loads(x) for x in raw[n].splitlines()]
    def c(n): return list(csv.DictReader(io.StringIO(raw[n].decode('utf-8'))))
    complete, config, env = j('completion.json'), j('config.json'), j('environment.json')
    check(set(complete['file_sha256'])==FILES-{'completion.json'},'Hash manifest membership')
    for name,digest in complete['file_sha256'].items(): check(sha(raw[name])==digest,'Hash mismatch: '+name)
    check(complete['source_commit']==env['source_commit']==config['source_commit']==COMMIT,'Commit identity')
    check(all(x['phase']=='MAIN' and x['pilot_included'] is False for x in (complete,config,env)), 'Phase separation')
    check(all(config[k]==v for k,v in env.items()),'Environment/config mismatch')
    check(env['seeds']==list(SEEDS) and env['budgets']==list(BUDGETS) and env['execution_order_seed']==4242 and env['mutation_seed']==4242,'Design settings')
    check(env['timeout_seconds']==5 and env['timing_repetitions']==5 and env['warmups']==1,'Measurement settings')
    protocol=(root/'docs/EXPERIMENTAL_PROTOCOL.md').read_bytes()
    check(sha(protocol.replace(b'\r\n',b'\n'))==env['protocol_normalized_sha256'],'Protocol fingerprint')
    suites=j('frozen_suites.json'); lookup={s['suite_id']:s for s in suites}
    expected={f'{m}-{st}-{se}-{b}' for m,st,se,b in itertools.product(MODULES,STRATEGIES,SEEDS,BUDGETS)}
    check(len(suites)==81 and set(lookup)==expected,'Suite matrix')
    # Preparation order is checked against stored frozen suites; execution order independently reconstructed below.
    check(config['preparation_order']==[s['suite_id'] for s in suites], 'Preparation order')
    for s in suites:
        m,st,se,b=s['module'],s['strategy'],s['seed'],s['budget']
        check(s['suite_id']==f'{m}-{st}-{se}-{b}' and len(s['cases'])==b,'Suite metadata')
        check(len({canonical(x['args']) for x in s['cases']})==s['unique_inputs'],'Unique input count')
        check(canonical(s['cases'])==canonical(lookup[f'{m}-{st}-{se}-50']['cases'][:b]),'Nested budget prefix')
    check(jl('inputs.jsonl')==[{'suite_id':s['suite_id'],'index':i,**case} for s in suites for i,case in enumerate(s['cases'])],'Input JSONL mirror')
    sr={x['suite_id']:x for x in c('suites.csv')};check(len(sr)==81 and len(c('suites.csv'))==81,'Suite CSV count')
    for sid,s in lookup.items():
        row=sr[sid]
        check(all(row[k]==str(v) for k,v in {'module':s['module'],'strategy':s['strategy'],'seed':s['seed'],'requested_budget':s['budget'],'actual_input_count':len(s['cases']),'unique_input_count':s['unique_inputs'],'input_preparation_ns':s['input_preparation_ns'],'source_commit':COMMIT}.items()),'Suite CSV mirror')
    manifest=j('mutant_manifest.json'); muts={x['mutant_id']:x for x in manifest}
    check(len(manifest)==len(muts)==65 and Counter(x['module'] for x in manifest)==COUNTS,'Manifest population')
    generated={}; original={}
    for m in MODULES:
        source=(root/'src/testquality_lab/benchmark'/f'{m}.py').read_text(encoding='utf-8-sig')
        check(sha(source.encode())==env['source_sha256'][m], 'Benchmark fingerprint '+m)
        original[m]=target(source,m)
        for mu in generate_mutants(m,source): generated[mu.mutant_id]=mu
    check(set(generated)==set(muts),'Regenerated mutant IDs')
    targets={}
    for mid,mu in generated.items():
        r=muts[mid]
        check(r['main_selected'] and r['validation_status']=='ELIGIBLE' and mu.validation_status=='ELIGIBLE','Eligibility')
        for key in ('module','source_fingerprint','operator','location','original_expression','replacement_expression'):
            check(getattr(mu,key)==r[key], 'Manifest metadata '+key)
        dump_options = {'show_empty': True} if sys.version_info >= (3, 13) else {}
        check(sha(ast.dump(ast.parse(mu.source), **dump_options).encode())==r['mutant_fingerprint'], 'Manifest AST fingerprint')
        check(canonical(mu.ast_path)==canonical(r['ast_path']),'Manifest AST path')
        check(ast.dump(ast.parse(mu.source))==ast.dump(ast.parse(r['source'])),'Manifest source AST')
        targets[mid]=target(mu.source,mu.module) # only regenerated trusted benchmark source, never archive code
    mc=c('mutants.csv'); check(len(mc)==65 and {r['mutant_id'] for r in mc}==set(muts),'Mutant CSV membership')
    for r in mc:
        m=muts[r['mutant_id']]
        for k in r:
            expected_value=m['location'] if k=='source_location' else m[k]
            check(r[k]==str(expected_value),'Mutant CSV metadata')
    baseline_calls=0
    for s in suites:
        for case in s['cases']:
            check(canonical(expected_outcome(s['module'],case['args']))==canonical(case['expected']), 'Oracle replay')
            check(canonical(outcome(original[s['module']],case['args']))==canonical(case['expected']), 'Baseline replay')
            baseline_calls+=1
    rng=random.Random(4242); base_order=sorted(lookup);rng.shuffle(base_order)
    pairs=[(sid,mid) for sid in sorted(lookup) for mid in sorted(muts) if lookup[sid]['module']==muts[mid]['module']];rng.shuffle(pairs)
    check(config['baseline_order']==base_order,'Randomized baseline order')
    check([(x['suite_id'],x['mutant_id']) for x in config['execution_order']]==pairs,'Randomized mutation order')
    measurements=j('baseline_measurements.json'); check(measurements==jl('baseline_progress.jsonl'),'Baseline progress mirror')
    check([r['suite_id'] for r in measurements]==base_order,'Actual baseline order')
    cov={r['suite_id']:r for r in c('coverage.csv')}; check(len(cov)==len(c('coverage.csv'))==81,'Coverage rows')
    timing=c('timing.csv');check(len(timing)==405,'Timing row count')
    for r in measurements:
        sid=r['suite_id'];s=lookup[sid]
        check(r['module']==s['module'] and r['source_sha256']==env['source_sha256'][s['module']] and r['actual_input_count']==s['budget'],'Measurement provenance')
        for a,b,percent,executed,missing in [('covered_statements','total_statements','line_coverage','executed_lines','missing_lines'),('covered_branches','total_branches','branch_coverage','executed_branches','missing_branches')]:
            e={canonical(x) for x in r[executed]};miss={canonical(x) for x in r[missing]}
            check(len(e)==r[a] and len(e|miss)==r[b] and not e&miss and abs(r[percent]-100*r[a]/r[b])<1e-9,'Coverage arithmetic')
            check(all(float(cov[sid][k])==r[k] for k in (a,b,percent)),'Coverage CSV mirror')
        ts=[x for x in timing if x['suite_id']==sid];check([int(x['repetition']) for x in ts]==list(range(1,6)) and [int(x['duration_ns']) for x in ts]==r['duration_ns'],'Timing CSV mirror')
        check(statistics.median(r['duration_ns'])==r['median_duration_ns'] and min(r['duration_ns'])>0,'Timing median')
    records=jl('mutation_runs.jsonl');check([(r['suite_id'],r['mutant_id']) for r in records]==pairs,'Pair completeness/order')
    csvruns=c('mutation_results.csv');check(len(csvruns)==len(records)==1755,'Attempt count')
    results={}; calls=0
    for r,cr in zip(records,csvruns):
        sid,mid=r['suite_id'],r['mutant_id'];s=lookup[sid];check(r['operator']==muts[mid]['operator'],'Run operator')
        check(len(r['attempts'])==1,'Unexpected retry in this dataset')
        a=r['attempts'][0];check(a['outcome'] in ('KILLED','SURVIVED') and a['requested_input_count']==a['executed_input_count']==s['budget'],'Pair outcome/count')
        mismatches=[i for i,case in enumerate(s['cases']) if canonical(outcome(targets[mid],case['args']))!=canonical(case['expected'])]
        check(mismatches==a['mismatch_indices'] and a['outcome']==('KILLED' if mismatches else 'SURVIVED'),'Mutation replay '+sid+' '+mid)
        for k,v in {'suite_id':sid,'mutant_id':mid,'attempt':1,**{k:a[k] for k in ('outcome','duration_ns','diagnostic_message','requested_input_count','executed_input_count')}}.items(): check(cr[k]==str(v),'Mutation CSV mirror')
        calls+=s['budget'];results[sid,mid]=a['outcome']
    check(calls==49725 and baseline_calls==2295,'Total calls')
    check(j('common_set_exclusions.json')==[] and complete['unresolved_pairs']==0 and complete['completed_pairs']==1755 and complete['baseline_suites']==81,'Completion counts')
    summary=c('main_summary.csv');check(len(summary)==81 and {r['suite_id'] for r in summary}==expected,'Summary rows')
    for r in summary:
        sid=r['suite_id'];s=lookup[sid];n=COUNTS[s['module']];k=sum(v=='KILLED' for (ss,mm),v in results.items() if ss==sid)
        vals={'module':s['module'],'strategy':s['strategy'],'seed':s['seed'],'budget':s['budget'],'selected_mutants':n,'killed':k,'survived':n-k,'timeout':0,'error':0,'invalid':0,'common_evaluable':n,'common_killed':k,'common_survived':n-k}
        check(all(r[x]==str(v) for x,v in vals.items()) and abs(float(r['mutation_score'])-100*k/n)<1e-9,'Summary recomputation')
    return {'source_commit':COMMIT,'verified_file_hashes':15,'suites':81,'mutants':65,'pairs':1755,'baseline_calls':baseline_calls,'mutant_calls':calls,'timing_samples':405,'outcomes':dict(Counter(results.values())),'mutation_campaign_duration_ns':complete['mutation_campaign_duration_ns'],'scope':'Integrity, structural and behavioral replay; not independent timing or coverage remeasurement.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--root',type=Path,default=Path.cwd());p.add_argument('--archive-evidence',action='store_true',help='Copy verified raw bytes to data/main/main-001, without overwriting')
    args=p.parse_args();raw=load(args.archive);report=audit(raw,args.root.resolve());print(json.dumps(report,indent=2));
    if args.archive_evidence:
        base=args.root/'data/main';dest=base/'main-001';attributes=base/'.gitattributes'
        check(not dest.exists() and not attributes.exists(),'Archive destination exists; no overwrite')
        dest.mkdir(parents=True);attributes.write_text('main-001/** -text\n',encoding='ascii')
        for name,data in raw.items(): (dest/name).write_bytes(data)
        print('Raw data archived; commit and push pending.')
    print('MAIN EVIDENCE AUDIT: PASSED')

if __name__=='__main__': main()
