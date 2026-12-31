"""D80, five groups in place of ten on seeds 27 and 28: A060. window_topk.py OUT, from the root of an export."""
from dev_model import *
import tempfile, chance, score_views
pi=load('pool_inputs','results/h21/robust-h21b/pool_inputs.py')
R={json.loads(l)['id'] for l in open('results/h27/routes.jsonl')}; h=pool(H27((27,28)),['results/h27/axes/m23.json'],R); st=json.load(open('results/h21/h27-window-topk/results.json'))
u=unit_sets(units_rule(h)['admitted'],[])['primary']; out=Path(sys.argv[1])/'m23-k5.json'
pi.round_robin(['results/h27/axes/m15-source.json','results/h27/axes/route-L8.json'],5,'m23-w50L8+routeL8',out)
score_views.AXIS_BUDGET=chance.AXIS_BUDGET=5; score_views.first_distinct.__defaults__=(5,)
s=row(h,np.ones((1,len(h.ids))),out,u)['rank_averaged']['score'][0]; f=chance.method_free_floor(chance.real_pool(h,u)['failing_gaps'],2000,0)['best_size_mean']
print('A060 units',u,'score',s,'floor',f,'ratio',s/f,'stored',st['pools']['two']['cells']['W50_k5']['m23']['ratio'],'under 1.2 by',1.2-s/f)
