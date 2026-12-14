"""Reproduce TQL-001 scientific figures as standalone vector SVGs (stdlib only)."""
from __future__ import annotations
import argparse
import hashlib
import html
import json
from pathlib import Path
from analyze_results import analyze, require

ROOT = Path(__file__).resolve().parents[1]
STRATEGIES = ('example', 'boundary', 'property')
MODULES = ('validator', 'pricing', 'intervals')
COLORS = dict(zip(STRATEGIES, ('#56789a', '#15765f', '#925c24')))
LABELS = dict(zip(STRATEGIES, ('Example', 'Boundary', 'Property')))
W, H = 800, 440


class Figure:
    def __init__(self, title, subtitle, foot):
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">', f'<title>{html.escape(title)}</title>', '<rect width="800" height="440" fill="white"/>']
        self.text(32, 32, title, 22, bold=True)
        self.text(32, 54, subtitle, 12)
        self.text(32, 418, foot, 11)
    def text(self,x,y,s,size=13,anchor='start',bold=False):
        self.parts.append(f'<text x="{x:.3f}" y="{y:.3f}" font-family="Arial, sans-serif" font-size="{size}" fill="#263746" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}">{html.escape(str(s))}</text>')
    def line(self,x,y,x2,y2,color='#cbd5df',width=1,dash=''):
        self.parts.append(f'<line x1="{x:.3f}" y1="{y:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{color}" stroke-width="{width}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
    def rect(self,x,y,w,h,color):
        self.parts.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{color}"/>')
    def point(self,x,y,strategy,r=5):
        c=COLORS[strategy]
        if strategy=='example': self.parts.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{c}" fill-opacity="0.75" stroke="white" stroke-width="0.7"/>')
        elif strategy=='boundary': self.parts.append(f'<rect x="{x-r:.3f}" y="{y-r:.3f}" width="{2*r}" height="{2*r}" fill="{c}" fill-opacity="0.75" stroke="white" stroke-width="0.7"/>')
        else: self.parts.append(f'<path d="M {x:.3f} {y-r-1:.3f} L {x-r-1:.3f} {y+r:.3f} L {x+r+1:.3f} {y+r:.3f} Z" fill="{c}" fill-opacity="0.75" stroke="white" stroke-width="0.7"/>')
    def legend(self):
        for i,s in enumerate(STRATEGIES):
            x=240+i*125; self.point(x,382,s); self.text(x+11,386,LABELS[s],12)
    def save(self,path):
        path.write_text('\n'.join(self.parts+['</svg>','']),encoding='utf-8',newline='\n')


def axis(f,x,y,w,h,xticks=(0,25,50,75,100),xlabel='',ylabel='Mutation score (%)'):
    f.text(x,y-12,ylabel,12)
    for t in range(0,101,20):
        py=y+h*(1-t/100); f.line(x,py,x+w,py); f.text(x-9,py+4,t,11,'end')
    f.line(x,y,x,y+h,'#526471'); f.line(x,y+h,x+w,y+h,'#526471')
    for t in xticks:
        px=x+w*t/100; f.text(px,y+h+17,t,11,'middle')
    if xlabel: f.text(x+w/2,y+h+35,xlabel,12,'middle')
    return lambda a,b:(x+w*a/100,y+h*(1-b/100))


def figures(data,output):
    report,tables=analyze(data)
    require(not output.exists(),'Output already exists; choose a new directory')
    require(not output.resolve().is_relative_to(data.resolve()),'Output must be outside raw data')
    output.mkdir(parents=True)
    d=tables['descriptive_statistics']; records=tables['suite_metrics']; corr=tables['correlations']
    def stat(s,m='all',b='all'):
        return next(r for r in d if (r['strategy'],r['module'],r['budget'])==(s,m,b))
    f=Figure('1 | Mutation detection by strategy','Mean and median of suite-level mutation scores; 27 suites per strategy.','TQL-001 / main-001 | Equal suite weights; not independent observations.')
    xy=axis(f,75,90,650,235,xticks=())
    for i,s in enumerate(STRATEGIES):
        center=17+33*i; a=stat(s); x,y=xy(center,a['mean_ms']); bottom=xy(center,0)[1]
        f.rect(x-29,y,58,bottom-y,COLORS[s]); _,my=xy(center,a['median_ms']); f.text(x,min(y,my)-11,f"{a['mean_ms']:.2f}%",13,'middle',True)
        f.line(x-36,my,x+36,my,'#17222e',3); f.text(x+40,my+4,f"{a['median_ms']:.1f}",11)
        f.text(x,346,LABELS[s],13,'middle')
    f.line(280,382,306,382,'#17222e',3); f.text(314,386,'Median (bar = mean)',12)
    f.save(output/'01_strategy_scores.svg')
    f=Figure('2 | Effect of input budget','Mean suite-level mutation score; 9 suites per strategy-budget combination.','TQL-001 / main-001 | Nested budgets; connected points are descriptive means.')
    xy=axis(f,85,90,630,235,xticks=(),xlabel='Input budget (cases)')
    for pos,b in zip((0,37.5,100),(10,25,50)): f.text(xy(pos,0)[0],342,b,12,'middle')
    for s in STRATEGIES:
        pts=[xy(p,stat(s,b=b)['mean_ms']) for p,b in zip((0,37.5,100),(10,25,50))]
        for (x,y),(xx,yy) in zip(pts,pts[1:]): f.line(x,y,xx,yy,COLORS[s],2.4)
        for x,y in pts:f.point(x,y,s,6)
    f.legend();f.save(output/'02_budget_effect.svg')
    f=Figure('3 | Branch coverage and mutation score','All 81 suites; 27 per module. Coincident points can overlap.','TQL-001 / main-001 | Spearman coefficients are descriptive; no significance tests.')
    for i,m in enumerate(MODULES):
        x=62+250*i; r=next(r['rho'] for r in corr if r['module']==m and r['budget']=='all' and r['metric']=='branch_coverage')
        f.text(x+93,83,f'{m.title()}  |  rho = {r:.3f}',13,'middle',True)
        xy=axis(f,x,112,186,190,xticks=(0,50,100),xlabel='Branch coverage (%)',ylabel='Mutation score (%)' if i==0 else '')
        for a in records:
            if a['module']==m:f.point(*xy(a['branch_coverage'],a['mutation_score']),a['strategy'],4)
    f.legend();f.save(output/'03_coverage_relationship.svg')
    f=Figure('4 | Equal coverage, unequal detection','H2: absolute mutation-score difference of at least 10 percentage points.','TQL-001 / main-001 | Groups are nested; counts are not independent.')
    h=report['H2']; groups=[('All eligible pairs',h['threshold_met'],h['eligible']),('Same seed',h['same_seed_threshold_met'],h['same_seed_eligible']),('Same seed + identical covered elements',h['same_seed_identical_elements_threshold_met'],h['same_seed_identical_elements'])]
    for i,(label,n,total) in enumerate(groups):
        y=104+i*86; f.text(38,y,label,14,bold=True);f.rect(38,y+10,650,25,'#e0e7ed');f.rect(38,y+10,650*n/total,25,'#15765f');f.text(705,y+28,f'{n}/{total}',14,bold=True)
    f.rect(38,374,15,12,'#15765f');f.text(60,385,'Threshold met',12);f.rect(230,374,15,12,'#e0e7ed');f.text(252,385,'Below threshold',12)
    f.save(output/'04_equal_coverage.svg')
    f=Figure('5 | Matched strategy contrasts','Median of three seed differences per condition, then median across nine conditions.','TQL-001 / main-001 | Positive values favor the first strategy; H3 threshold = 5 pp.')
    contrasts=report['median_condition_contrasts_pp']
    for i,(key,label) in enumerate([('boundary-example','Boundary - Example'),('property-example','Property - Example'),('boundary-property','Boundary - Property')]):
        y=112+i*76; val=contrasts[key]; f.text(40,y,label,14); f.rect(245,y-18,9*val,25,'#15765f' if key=='property-example' else '#56789a'); f.text(253+9*val,y,f'{val:.2f} pp',13,bold=True)
    for t in range(0,51,10):
        x=245+9*t;f.line(x,300,x,307,'#526471');f.text(x,323,t,11,'middle')
    f.line(245,300,695,300,'#526471');f.text(470,347,'Mutation-score difference (percentage points)',12,'middle')
    f.line(290,166,290,202,'#17222e',1.5,'4 3'); f.text(290,215,'5 pp',10,'middle')
    f.save(output/'05_matched_contrasts.svg')
    f=Figure('6 | Computational cost by strategy','Median of suite runtimes and median input-preparation durations (27 suites each).','TQL-001 / main-001 | Different units and scales; timing on a single Windows machine.')
    for j,(metric,title,unit) in enumerate([('median_runtime_us','Baseline execution','us'),('median_preparation_ms','Input preparation','ms')]):
        x=45+380*j; maxv=max(stat(s)[metric] for s in STRATEGIES)*1.10; f.text(x,92,title,15,bold=True)
        for i,s in enumerate(STRATEGIES):
            y=140+65*i; v=stat(s)[metric]; f.text(x,y,LABELS[s],12); f.rect(x,y+8,300*v/maxv,17,COLORS[s]);f.text(x,y+41,f'{v:.3f} {unit}',12)
        f.text(x,360,f'Linear scale: 0 to {maxv:.1f} {unit}',11)
    f.save(output/'06_computational_cost.svg')
    manifest={'source_commit':report['source_commit'],'completion_sha256':report['completion_sha256'],'files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output.glob('*.svg'))}}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')
    return manifest


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data',type=Path,default=ROOT/'data/main/main-001');p.add_argument('--output',type=Path,default=ROOT/'analysis/figures/main-001');a=p.parse_args();print(json.dumps(figures(a.data,a.output),indent=2));print('SCIENTIFIC FIGURES GENERATED')
