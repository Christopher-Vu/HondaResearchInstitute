"""D80, seeds 27 to 29: A022 and A031. Run from the root of an export."""
from pool_of_routes import *
def load(name,p):
    s=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(s); sys.modules[name]=m; s.loader.exec_module(m); return m
# A022 three seeds
st=json.load(open('results/h21/h27-m15-vs-m23-ci/results.json')); u=st['units']; print('three-seed units',u,'routes',st['routes'])
m=pool(H27((27,28,29)),['results/h27/axes3/m23.json']); print('failing',sum(r['failed'] for r in m.routes),'own rule',units_rule(m)['admitted'])
w=build_pool({'p':m},2000,0).weights['p']; s={k:row(m,w,f'results/h27/axes3/{k}.json',u)['rank_averaged']['score'] for k in ('m15-source','m23')}
print('A022',contrast(s['m15-source'],s['m23']),'scores',s['m15-source'][0],s['m23'][0])
# A031 / A018
R=[json.loads(l) for l in open('results/h27/routes.jsonl')]; print('A031',sum((not r['success']) and r['scenario']=='PedestriansOnRoad' for r in R))
m2=pool(H27((27,28)),['results/h27/axes/m23.json'],{r['id'] for r in R}); print('   unit slices failing',len(m2.failing_slice('F2D_PedestriansOnRoad')))
