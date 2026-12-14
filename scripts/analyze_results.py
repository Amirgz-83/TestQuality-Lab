"""Reproduce the descriptive analysis of TQL-001 main-001 (standard library only)."""
from __future__ import annotations
import argparse
import csv
import hashlib
import itertools
import json
import math
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES = ('validator', 'pricing', 'intervals')
STRATEGIES = ('example', 'boundary', 'property')
SEEDS = (101, 202, 303)
BUDGETS = (10, 25, 50)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rank(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    result = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and values[order[j]] == values[order[i]]:
            j += 1
        for k in order[i:j]:
            result[k] = (i + 1 + j) / 2
        i = j
    return result


def spearman(x, y):
    require(len(x) == len(y), 'Unequal correlation vectors')
    if len(x) < 2 or len(set(x)) < 2 or len(set(y)) < 2:
        return None
    return st.correlation(rank(x), rank(y))


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def unique(items, key):
    out = {key(x): x for x in items}
    require(len(out) == len(items), 'Duplicate records')
    return out


def load(data):
    completion = json.loads((data / 'completion.json').read_text(encoding='utf-8'))
    hashes = completion['file_sha256']
    require(len(hashes) == 15 and completion['main_experiment'] and not completion['pilot_included'], 'Unexpected dataset')
    for name, digest in hashes.items():
        require(Path(name).name == name, 'Invalid payload filename')
        require(hashlib.sha256((data / name).read_bytes()).hexdigest() == digest, f'Hash mismatch: {name}')
    require(completion['unresolved_pairs'] == 0, 'Unresolved pairs: revise analysis for incomplete outcomes')
    require(json.loads((data / 'common_set_exclusions.json').read_text()) == [], 'Unexpected common-set exclusions')
    suites = unique(rows(data/'suites.csv'), lambda x:x['suite_id'])
    cov = unique(rows(data/'coverage.csv'), lambda x:x['suite_id'])
    summary = unique(rows(data/'main_summary.csv'), lambda x:x['suite_id'])
    baselines = unique(json.loads((data/'baseline_measurements.json').read_text()), lambda x:x['suite_id'])
    require(set(suites) == set(cov) == set(summary) == set(baselines), 'Suite identifiers differ')
    mutants = rows(data/'mutants.csv')
    selected = defaultdict(set)
    for m in mutants:
        if m['main_selected'] == 'True':
            require(m['validation_status']=='ELIGIBLE' and m['mutant_id'] not in selected[m['module']], 'Invalid selected mutant')
            selected[m['module']].add(m['mutant_id'])
    require({k:len(v) for k,v in selected.items()} == {'validator':25,'pricing':27,'intervals':13}, 'Unexpected mutant population')
    pairs = unique(rows(data/'mutation_results.csv'), lambda x:(x['suite_id'],x['mutant_id']))
    timings = defaultdict(dict)
    for t in rows(data/'timing.csv'):
        k,r=t['suite_id'],int(t['repetition'])
        require(r not in timings[k], 'Duplicate timing sample')
        timings[k][r]=int(t['duration_ns'])
    require(set(timings)==set(suites), 'Timing suite mismatch')
    result=[]; seen=set(); expected_pairs=set()
    for sid, s in suites.items():
        m,g,seed,b=s['module'],s['strategy'],int(s['seed']),int(s['requested_budget'])
        n=int(s['actual_input_count']); require(n==b, 'Unequal actual budget')
        require(s['source_commit']==completion['source_commit'], 'Source commit mismatch')
        seen.add((m,g,seed,b)); ids=selected[m]
        expected_pairs.update((sid,mid) for mid in ids)
        rr=[pairs[sid,mid] for mid in ids]
        require(all(p['outcome'] in ('KILLED','SURVIVED') and int(p['executed_input_count'])==n for p in rr), 'Unexpected outcome or incomplete input execution')
        k=sum(p['outcome']=='KILLED' for p in rr); score=100*k/len(ids)
        ss=summary[sid]; require(int(ss['common_evaluable'])==len(ids) and int(ss['common_killed'])==k and math.isclose(float(ss['mutation_score']),score), 'Summary mismatch')
        c=cov[sid]; base=baselines[sid]
        lc,bc,lt,bt=[int(c[x]) for x in ('covered_statements','covered_branches','total_statements','total_branches')]
        line,branch=100*lc/lt,100*bc/bt
        require(math.isclose(float(c['line_coverage']),line) and math.isclose(float(c['branch_coverage']),branch), 'Coverage arithmetic mismatch')
        lines=frozenset(base['executed_lines']); branches=frozenset(tuple(x) for x in base['executed_branches'])
        require(len(lines)==lc and len(branches)==bc and int(base['actual_input_count'])==n, 'Coverage identity mismatch')
        require(set(timings[sid])==set(range(1,6)), 'Missing timing samples')
        ts=[timings[sid][i] for i in range(1,6)]
        require(ts==base['duration_ns'] and st.median(ts)==base['median_duration_ns'], 'Timing mismatch')
        result.append(dict(suite_id=sid,module=m,strategy=g,seed=seed,budget=b,actual_inputs=n,unique_inputs=int(s['unique_input_count']),killed=k,survived=len(ids)-k,evaluable=len(ids),mutation_score=score,line_count=lc,branch_count=bc,line_coverage=line,branch_coverage=branch,runtime_us=st.median(ts)/1000,preparation_ms=int(s['input_preparation_ns'])/1e6,mutant_execution_ms=sum(int(p['duration_ns']) for p in rr)/1e6,lines=lines,branches=branches))
    require(seen==set(itertools.product(MODULES,STRATEGIES,SEEDS,BUDGETS)) and len(result)==81, 'Incomplete experimental matrix')
    require(set(pairs)==expected_pairs and len(pairs)==1755, 'Incomplete mutation matrix')
    return sorted(result,key=lambda r:r['suite_id']), completion


def analyze(data):
    records, completion=load(data)
    correlations=[]
    for module in (*MODULES,'pooled'):
        for budget in (None,*BUDGETS):
            group=[r for r in records if (module=='pooled' or r['module']==module) and (budget is None or r['budget']==budget)]
            for metric in ('branch_coverage','line_coverage'):
                correlations.append(dict(module=module,budget=budget if budget is not None else 'all',metric=metric,n=len(group),rho=spearman([r[metric] for r in group],[r['mutation_score'] for r in group])))
    primary=[r['rho'] for r in correlations if r['module'] in MODULES and r['budget']=='all' and r['metric']=='branch_coverage' and r['rho'] is not None]
    rho=st.median(primary) if primary else None
    equal=[]; near=[]; paired=[]
    for a,b in itertools.combinations(records,2):
        if a['module']!=b['module'] or a['budget']!=b['budget'] or a['actual_inputs']!=b['actual_inputs'] or a['strategy']==b['strategy']: continue
        require(a['evaluable']==b['evaluable'], 'Different denominators')
        d=abs(a['mutation_score']-b['mutation_score']); same=a['seed']==b['seed']
        row=dict(module=a['module'],budget=a['budget'],suite_a=a['suite_id'],suite_b=b['suite_id'],same_seed=same,score_a=a['mutation_score'],score_b=b['mutation_score'],absolute_delta_pp=d,threshold_met=d>=10-1e-10,identical_elements=a['lines']==b['lines'] and a['branches']==b['branches'],line_delta_pp=abs(a['line_coverage']-b['line_coverage']),branch_delta_pp=abs(a['branch_coverage']-b['branch_coverage']))
        if a['line_count']==b['line_count'] and a['branch_count']==b['branch_count']: equal.append(row)
        if row['line_delta_pp']<=5+1e-10 and row['branch_delta_pp']<=5+1e-10: near.append(row)
    for m,b,seed in itertools.product(MODULES,BUDGETS,SEEDS):
        g={r['strategy']:r for r in records if (r['module'],r['budget'],r['seed'])==(m,b,seed)}
        for a,z in (('property','example'),('boundary','example'),('boundary','property')):
            paired.append(dict(module=m,budget=b,seed=seed,contrast=f'{a}-{z}',delta_ms_pp=g[a]['mutation_score']-g[z]['mutation_score'],delta_runtime_us=g[a]['runtime_us']-g[z]['runtime_us'],delta_preparation_ms=g[a]['preparation_ms']-g[z]['preparation_ms']))
    conditions=[]
    for m,b,contrast in itertools.product(MODULES,BUDGETS,('property-example','boundary-example','boundary-property')):
        g=[r for r in paired if (r['module'],r['budget'],r['contrast'])==(m,b,contrast)]
        conditions.append(dict(module=m,budget=b,contrast=contrast,seed_blocks=len(g),median_delta_ms_pp=st.median(r['delta_ms_pp'] for r in g),median_delta_runtime_us=st.median(r['delta_runtime_us'] for r in g),median_delta_preparation_ms=st.median(r['delta_preparation_ms'] for r in g)))
    contrasts={c:st.median(r['median_delta_ms_pp'] for r in conditions if r['contrast']==c) for c in ('property-example','boundary-example','boundary-property')}
    h3=contrasts['property-example']; h2=sum(r['threshold_met'] for r in equal); same=[r for r in equal if r['same_seed']]
    descriptive=[]
    for strategy in STRATEGIES:
        for module in ('all',*MODULES):
            for budget in ('all',*BUDGETS):
                g=[r for r in records if r['strategy']==strategy and (module=='all' or r['module']==module) and (budget=='all' or r['budget']==budget)]
                descriptive.append(dict(strategy=strategy,module=module,budget=budget,n=len(g),mean_ms=st.mean(r['mutation_score'] for r in g),median_ms=st.median(r['mutation_score'] for r in g),min_ms=min(r['mutation_score'] for r in g),max_ms=max(r['mutation_score'] for r in g),mean_line_coverage=st.mean(r['line_coverage'] for r in g),mean_branch_coverage=st.mean(r['branch_coverage'] for r in g),median_runtime_us=st.median(r['runtime_us'] for r in g),median_preparation_ms=st.median(r['preparation_ms'] for r in g),median_mutant_execution_ms=st.median(r['mutant_execution_ms'] for r in g),killed=sum(r['killed'] for r in g),evaluable=sum(r['evaluable'] for r in g)))
    report=dict(author='Amirhossein Goudarzi',dataset='main-001',source_commit=completion['source_commit'],completion_sha256=hashlib.sha256((data/'completion.json').read_bytes()).hexdigest(),suites=len(records),pairs=sum(r['evaluable'] for r in records),killed=sum(r['killed'] for r in records),H1=dict(status='Inconclusive' if len(primary)<2 else 'Supported' if rho>0 else 'Not Supported',median_rho=rho,defined_modules=len(primary)),H2=dict(status='Inconclusive' if not equal else 'Supported' if h2 else 'Not Supported',eligible=len(equal),threshold_met=h2,same_seed_eligible=len(same),same_seed_threshold_met=sum(r['threshold_met'] for r in same),same_seed_identical_elements=sum(r['identical_elements'] for r in same),same_seed_identical_elements_threshold_met=sum(r['identical_elements'] and r['threshold_met'] for r in same),near_coverage_eligible=len(near),max_delta_pp=max((r['absolute_delta_pp'] for r in equal),default=None)),H3=dict(status='Supported' if h3>=5 else 'Not Supported',median_delta_pp=h3,module_budget_conditions=9),median_condition_contrasts_pp=contrasts,scope='Descriptive criteria only; no significance tests. H2 primary uses all eligible cross-strategy pairs; same-seed subset reported separately. No unresolved or excluded mutants in this dataset.')
    return report, {'suite_metrics':[{k:v for k,v in r.items() if k not in ('lines','branches')} for r in records],'descriptive_statistics':descriptive,'correlations':correlations,'equal_coverage_pairs':equal,'near_coverage_pairs':near,'matched_seed_differences':paired,'condition_differences':conditions}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--data',type=Path,default=ROOT/'data/main/main-001'); p.add_argument('--output',type=Path,default=ROOT/'analysis/main-001'); args=p.parse_args()
    report,tables=analyze(args.data)
    require(not args.output.exists(), 'Output already exists; choose a new output directory')
    require(not args.output.resolve().is_relative_to(args.data.resolve()), 'Output must be separate from raw data')
    args.output.mkdir(parents=True)
    for name,table in tables.items():
        with (args.output/f'{name}.csv').open('w',encoding='utf-8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n');writer.writeheader();writer.writerows(table)
    (args.output/'hypothesis_evaluation.json').write_bytes((json.dumps(report,indent=2,ensure_ascii=False)+'\n').encode())
    print(json.dumps(report,indent=2));print('STATISTICAL ANALYSIS COMPLETE')


if __name__=='__main__': main()
