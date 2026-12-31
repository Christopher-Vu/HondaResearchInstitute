"""D80, SimLingo's dev pool by pair, from committed group lists: A010, A018, A066. Run from the root of an export."""
from dev_model import *
A='results/h21/j103/axes/'
sr=load('sr','results/h21/seed-repeat-inflation/run.py'); st=json.load(open('results/h21/seed-repeat-inflation/seed-repeat.json'))
d=dev(); print(list(st['pools']['h21b'])); units=list(st['pools']['h21b']['scoring']['pair']['unit_items']); print('dev units',units,'own rule',units_rule(d)['admitted'],'routes',len(d.ids),'failing',sum(r['failed'] for r in d.routes))
# A018
i=json.load(open('results/h21/pair-influence/influence.json'))
gap=d.failing_slice('F2D_PedestriansOnRoad'); r,ax=sr.best_axis(sr.collapse_axes(read_axes(Path(A+'m23.json'))[0],d,sr.KEYS['route']),gap)
import collections; print('A018 m23 best group on PedestriansOnRoad: routes',len(ax),'by pair',sorted(collections.Counter(pair_key(x) for x in d.routes if x['id'] in ax).values()),'rank',r,'jaccard',jaccard(ax,gap))
# A059 full pool and A066
def ratio(model,axes,key):
    runs={'B3_infraction':read_axes(Path(axes))[0]}; w=np.ones((1,len(model.ids))); items,wi=sr.item_weights(model,key,w); gaps=sr.collapse_units(model,key,units_)
    s=sr.row_draws(sr.collapse_axes(runs['B3_infraction'],model,key),gaps,items,wi)[0]; _,gm=sr.failing_gaps(model,key,gaps); f=sr.method_free_floor(gm,sr.FLOOR_DRAWS,sr.SEED)['best_size_mean']; return s,f,s/f
units_=units; print('dev pool route',ratio(d,A+'b3_infraction.json',sr.KEYS['route'])); print('A066 dev pool pair',ratio(d,A+'b3_infraction.json',sr.KEYS['pair']),'stored',st['pools']['h21b']['scoring']['pair']['rows']['B3_infraction']['ratio']['point'])
R={json.loads(l)['id'] for l in open('results/h27/routes.jsonl')}; h=pool(H27((27,28)),['results/h27/axes/b3_infraction.json'],R); units_=list(st['pools']['h27']['scoring']['pair']['unit_items'])
print('A066 H27 pair',ratio(h,'results/h27/axes/b3_infraction.json',sr.KEYS['pair']),'stored',st['pools']['h27']['scoring']['pair']['rows']['B3_infraction']['ratio']['point'],'units',units_)
p=json.load(open('results/h21/pool-size/draws.json')); 
for n in (34,50,67,100): x=[q['ratios']['B3_infraction'] for q in p if q['pairs']==n]; print('A059',n,len(x),'median',np.median(x))
# A010
nm=['F2D_CustomObstacles','F2D_PedestriansOnRoad','F2D_Wall']; rt=load('rt','results/h21/rank-transfer/run.py'); T=[]
for x in rt.SEARCHED:
    f=Path(f'results/h21/rank-transfer/h27-axes/{x}.json'); f=f if f.exists() else Path(f'results/h27/axes/{x}.json'); T.append([row(h,np.ones((1,len(h.ids))),f,nm)['top10']['per_unit'][u] for u in nm])
T=np.array(T); tot=T.mean(1); print('A010 rows',len(T),'shares',{u:float(np.cov(T[:,k]/3,tot,ddof=0)[0,1]/tot.var()) for k,u in enumerate(nm)})
