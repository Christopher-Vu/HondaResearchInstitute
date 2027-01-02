"""D80, seeds 27 to 29 against D63's dealt units: M056, M057, M061, M062. fresh_deals.py OUT (as written by first_three_files.py), from the root of an export."""
import sys, importlib.util, json, numpy as np
from pathlib import Path
sys.path.insert(0,'results/h21/d63-dealt-units-null')
spec=importlib.util.spec_from_file_location('d63','results/h21/d63-dealt-units-null/run.py'); d63=importlib.util.module_from_spec(spec); sys.modules['d63']=d63; spec.loader.exec_module(d63)
P=Path(sys.argv[1])
m=d63.views.load_model('s27_29',P/'manifest.json',P/'routes.jsonl',None)
units=d63.views.unit_sets(d63.views.units_rule(m)['admitted'],[])['primary']
print('M056 units',len(units),'printed 5'); print('M057 failing pairs behind them',len({d63.views.pair_key(r) for r in m.routes if r['failed'] and r['role']=='pilot_slice' and set(r['practice_gaps'])&set(units)}),'printed 27'); rows={'caption':'results/h28/axes-s27-29.json','B3_behaviour':'results/h27/axes3/b3_behaviour.json','B3_infraction':'results/h27/axes3/b3_infraction.json'}
t=d63.Table(m,{k:d63.views.read_axes(Path(v)) for k,v in rows.items()},units)
stream=list(d63.d62.POOLS).index('s27_29')
real=t.scores(t.labels[None])
null=t.scores(t.deal(d63.MATCHED,d63.TRIES,np.random.default_rng([63,stream,d63.STREAMS[d63.MATCHED]])))
k=d63.LOCKED
b=d63.beside(null[k,'caption']-null[k,'B3_behaviour'],float(real[k,'caption'][0]-real[k,'B3_behaviour'][0]))
print('stream',stream,'matched deal, captions minus behaviour',b,'printed +0.031 and 0.100')
s=[c for c in json.load(open('results/h21/d63-dealt-units-null/results.json'))['pools']['s27_29']['cells'] if c['row']=='caption' and c['rival']=='B3_behaviour' and c['metric']==k][0]['lead']['matched']
print('stored',s)
