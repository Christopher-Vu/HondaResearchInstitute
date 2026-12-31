"""D80, SimLingo's test pool from committed lists of failing drives: M005, M006, M007, M024, M044. Run from the root of an export."""
import json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'results/h21/chance-floor'); sys.path.insert(0,'results/h21/rescore-final')
import score_views as V, chance as C
def axes(p): return [set(a['rollouts']) for a in json.load(open(p))['axes']]
M=json.load(open('configs/rollout/f2d-test-simlingo.manifest.json'))
A=axes('results/h21/rescore-final/simlingo/b3_infraction.json'); fail=set().union(*A)
S=json.load(open('results/h21/rescore-final/simlingo/score.json'))
print('M006 failing drives listed', len(fail), 'printed 357; no "none" group:', [a['name'] for a in json.load(open('results/h21/rescore-final/simlingo/b3_infraction.json'))['axes']])
cnt=S['units_rule']['simlingo']['counts']
print('M005 scored = sum over types', sum(c['slice']+c['twin'] for c in cnt.values()), 'printed 1185')
full=V.Model('s',[{**e,'failed':e['id'] in fail} for e in M])  # all 1,200 routes; 15 unscored ones are not named one by one
tc=V.type_counts(full)
print('failing by type agree with score.json:', all(tc[g][0]==c['fail_slice'] and tc[g][2]==c['fail_twin'] for g,c in cnt.items()))
adm=[g for g,c in cnt.items() if V.admits(c['fail_slice'],c['slice'],c['fail_twin'],c['twin'])]
prim=sorted(g for g in adm if g!='F2D_Wall'); print('M007 units from committed totals', len(prim),'printed 7; with 1,200 routes as base:',len([g for g in V.units_rule(full)['admitted'] if g!='F2D_Wall']))
sizes=sorted((tc[g][0] for g in prim),reverse=True); print('sizes counted from drives', sizes, 'used by d71: 46 24 22 17 13 7 6')
pairs={V.pair_key(r) for r in full.routes if r['failed'] and r['role']=='pilot_slice' and set(r['practice_gaps'])&set(prim)}; print('M044 failing pairs behind the units', len(pairs), 'printed 32')
print('Wall test pool', tc['F2D_Wall'], cnt['F2D_Wall'])
idx={r['id']:i for i,r in enumerate([r for r in full.routes if r['failed']])}
gaps=V.membership([full.failing_slice(g) for g in prim], idx)
fl=C.method_free_floor(gaps,2000,0); print('M024 best-size floor', fl['best_size'], fl['best_size_mean'], 'printed 0.062')
ax=V.first_distinct([frozenset(a) for a in A]); print('B3-infraction score', np.mean([V.rank_averaged_best_match(ax,full.failing_slice(g)) for g in prim]))
