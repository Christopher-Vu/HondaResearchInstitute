"""D80: writes manifest.json and routes.jsonl of SimLingo's seeds 27 to 29 from committed files: the scored routes stand in one source file of the third seed's study, the failing
ones in the list of described drives (until 2027-01-01 they came from the group lists, which name the same drives). first_three_files.py OUT, from the root of an export."""
import json,sys
from pathlib import Path
man=[e for s in (27,28,29) for e in json.load(open(f'configs/rollout/f2d-h27-s{s}.manifest.json'))]
ax=json.load(open('results/h27/axes3/b3_behaviour.json'))['axes']
fb=set().union(*[set(a['rollouts']) for a in ax])
fi=set().union(*[set(a['rollouts']) for a in json.load(open('results/h27/axes3/b3_infraction.json'))['axes']])
j=json.load(open('results/h21/h27-three-seed-rank-transfer/h27x3-axes/j42-source.json'))
def ids(o):
    if isinstance(o,dict):
        for k,v in o.items():
            if len(k)==7 and k.isdigit(): yield k
            yield from ids(v)
    elif isinstance(o,list):
        for v in o: yield from ids(v)
    elif isinstance(o,str) and len(o)==7 and o.isdigit(): yield o
sc=set(j['frames_from_split_to_end'])
lost={m['route'] for m in json.load(open('results/h28/mapping.json'))['mapping'].values() if m['route'][:2] in ('27','28','29')}
print('scored',len(sc),sc==set(ids(j)),'fail',len(lost),'same as in the group lists',lost==fb==fi,'all scored',lost<=sc)
r0={}
for l in open('results/h27/routes.jsonl'):
    r=json.loads(l)
    if 'success' in r: r0[r['id']]=r['success']
print('check 27/28 scored equal', {k for k in sc if k[:2] in('27','28')}==set(r0), {k for k,v in r0.items() if not v}=={k for k in lost if k[:2]!='29'})
T=Path(sys.argv[1]); 
json.dump(man,open(T/'manifest.json','w'))
with open(T/'routes.jsonl','w') as f:
    for i in sorted(sc): f.write(json.dumps({'id':i,'success':i not in lost})+'\n')
