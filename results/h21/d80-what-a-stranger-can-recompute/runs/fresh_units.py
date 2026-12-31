"""H28 cells from committed files only: failing routes (results/h28/mapping.json), planned routes and types (configs/rollout), groups (axes files)."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, 'results/h21/rescore-final')
from score_views import *
seeds = {'s27-31': range(27, 32), 's27-29': range(27, 30), 's30-31': range(30, 32)}
failing = {m['route'] for m in json.load(open('results/h28/mapping.json'))['mapping'].values()}
printed = {'s27-31': (7, 40), 's27-29': (5, 27), 's30-31': (5, 33)}
for t, ss in seeds.items():
    man = [e for s in ss for e in json.load(open(f'configs/rollout/f2d-h27-s{s}.manifest.json'))]
    routes = [{**e, 'failed': e['id'] in failing} for e in man]
    m = Model('h28', routes)
    stored = json.load(open(f'results/h28/read-{t}.json'))
    mine = units_rule(m)
    st = stored['units_rule']['counts']
    same_fail = all(mine['counts'][g]['fail_slice'] == c['fail_slice'] and mine['counts'][g]['fail_twin'] == c['fail_twin'] for g, c in st.items())
    adm = sorted(g for g, c in st.items() if admits(c['fail_slice'], c['slice'], c['fail_twin'], c['twin']))
    prim = [g for g in adm if g != 'F2D_Wall']
    print(t, 'planned', len(routes), 'failing', sum(r['failed'] for r in routes), 'fail counts by type equal stored', same_fail,
          '| rule on stored scored counts: units', len(prim), prim == stored['primary_units'], '| rule on planned counts gives same units', [g for g in mine['admitted'] if g != 'F2D_Wall'] == stored['primary_units'])
    fp = {pair_key(r) for r in routes if r['failed'] and r['role'] == 'pilot_slice' and set(r['practice_gaps']) & set(prim)}
    print('   failing pairs behind the units', len(fp), 'printed', printed[t])
    pool = build_pool({'h28': m}, 2000, 0)
    rows = {'caption': {'h28': Path(f'results/h28/axes-{t}.json')}}
    if t == 's27-29':
        rows['B3_behaviour'] = {'h28': Path('results/h27/axes3/b3_behaviour.json')}
    tab = score_unit_set(pool, rows, {'h28': prim}, 'B3_behaviour' if 'B3_behaviour' in rows else None)
    print('   caption score', tab['rows']['caption']['rank_averaged'], 'stored', stored['rows']['caption']['rank_averaged'], tab['rows']['caption'].get('minus_B3_behaviour'), 'stored', stored['rows']['caption']['minus_B3_behaviour'])
