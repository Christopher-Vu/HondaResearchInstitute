"""D80, SimLingo's dev pool and the test pool's infraction groups: M003, M004, A048, A054. After dev_pool_files.py, from the root of the export."""
import json,sys
sys.path.insert(0,'results/h21/rescore-final'); import score_views as V
from pathlib import Path
m=V.load_model('h21b',Path('results/h21/h21b/manifest.json'),Path('results/h21/h21b/routes.jsonl'),None)
print('M003/M004', len(m.ids), sum(r['failed'] for r in m.routes)); u=V.units_rule(m)
print('A054 primary units', len(V.unit_sets(u['admitted'],[])['primary']), 'Wall', u['counts']['F2D_Wall'])
A={a['name']:set(a['rollouts']) for a in json.load(open('results/h21/h21b/axes/b3_infraction.json'))['axes']}
alone=lambda groups: set().union(*[v for k,v in groups.items() if 'lane' in k])-set().union(*[v for k,v in groups.items() if 'lane' not in k]); lane=alone(A); print('A048 lane departures alone, dev', len(lane), 'of', len(set().union(*A.values())))
T={a['name']:set(a['rollouts']) for a in json.load(open('results/h21/rescore-final/simlingo/b3_infraction.json'))['axes']}
print('test pool lane alone', len(alone(T)))
