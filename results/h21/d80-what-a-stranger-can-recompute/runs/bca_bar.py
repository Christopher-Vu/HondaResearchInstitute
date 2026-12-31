"""D80, the bar of 0.002: A076. Run from the root of an export."""
import time; t0=time.time()
from dev_model import *
b=load('bca_floor_run','results/h21/bca-floor/run.py'); st=json.load(open('results/h21/bca-floor/ratios.json'))
b.ROWS=b.ci.ROWS={'B3_infraction':'b3_infraction'}; d=dev(); full=b.ci.Model if hasattr(b.ci,'Model') else Model
def go(model,axes):
    b.ci.load_model=lambda *a: model
    paths={'res':Path('.'),'axes':axes}; _,dr=b.ci.bootstrap(paths); return {'paths':paths,**dr}
R={json.loads(l)['id'] for l in open('results/h27/routes.jsonl')}; h=pool(H27((27,28)),['results/h27/axes/b3_infraction.json'],R)
m28=full('p',[r for r in h.routes if r['seed']==28]); ids=set(m28.ids); ax=sorted([[r for r in a if r in ids] for a in read_axes(Path('results/h27/axes/b3_infraction.json'))[0]],key=lambda a:-len(a)); ax=[frozenset(a) for a in ax if a]
u=b.ci.primary_units(m28); idx={r:i for i,r in enumerate(m28.ids)}; s=run_unit_scores(membership(first_distinct(ax),idx),membership([m28.failing_slice(g) for g in u],idx),np.ones((1,len(idx))))['rank_averaged'].mean()
p28=s/b.ci.method_free_floor(b.ci.real_pool(m28,u)['failing_gaps'],2000,0)['best_size_mean']; print('seed 28',p28,'stored',st['pools']['s28']['ratios']['B3_infraction']['point'],flush=True)
if True:
    low={}
    for x in (24,25,26):
        boot=go(full('p',[r for r in d.routes if r['seed']==x]),Path(f'results/h21/robust-h21b/s{x}/axes')); jack=b.jackknife(boot); c=b.cell(boot['ratios']['B3_infraction'],jack['B3_infraction'])
        low[x]=c['bca']['interval'][0]; print(x,'BCa lower end',low[x],'stored',st['pools'][f's{x}']['ratios']['B3_infraction']['bca']['interval'][0],round(time.time()-t0),'s',flush=True)
    print('A076 bar',min(low.values()),'seed 28 lies below by',min(low.values())-p28)
