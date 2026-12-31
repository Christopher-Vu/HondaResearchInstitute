"""D80, sub-pools of the dev pool: A059. Run from the root of an export."""
from dev_model import *
from chance import method_free_floor, real_pool
p={q['draw']:q for q in json.load(open('results/h21/pool-size/draws.json'))}; d=dev()
pairs=sorted({pair_key(r) for r in d.routes}); rng=np.random.default_rng(0); out={}
run=[frozenset(a) for a in read_axes(Path('results/h21/j103/axes/b3_infraction.json'))[0]]
for size in (34,50,67):
    for k in range(10):
        keep=set(rng.choice(pairs,size=size,replace=False).tolist()); q=p[f'n{size}-d{k}']
        m=Model('s',[r for r in d.routes if pair_key(r) in keep]); ids=set(m.ids); u=q['units']
        ax=sorted([a&ids for a in run if a&ids],key=lambda a:-len(a)); f=method_free_floor(real_pool(m,u)['failing_gaps'],2000,0)['best_size_mean']
        idx={r:i for i,r in enumerate(m.ids)}; s=run_unit_scores(membership(first_distinct(ax),idx),membership([m.failing_slice(g) for g in u],idx),np.ones((1,len(idx))))['rank_averaged'].mean()
        out.setdefault(size,[]).append(s/f); print(size,k,'failing',sum(r['failed'] for r in m.routes),q['failing'],'units same',[g for g in units_rule(m)['admitted'] if g!='F2D_Wall']==u,'floor',round(f-q['floor'],12),'ratio',round(s/f,6),round(q['ratios']['B3_infraction'],6))
print({k:float(np.median(v)) for k,v in out.items()})
