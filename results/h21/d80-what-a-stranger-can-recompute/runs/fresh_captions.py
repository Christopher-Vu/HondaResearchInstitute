"""D80, seeds 27 to 31: A011 and A078. Run from the root of an export."""
from pool_of_routes import *
def load(name,p):
    s=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(s); sys.modules[name]=m; s.loader.exec_module(m); return m
d54=load('d54','results/h21/d54-h28-size-null/run.py'); old=json.load(open('results/h21/d54-h28-size-null/results.json')); u=old['units']
m=pool(H27((27,28,29,30,31)),['results/h28/axes-s27-31.json']); runs=read_axes(Path('results/h28/axes-s27-31.json')); one=np.ones((1,len(m.ids)))
un=d54.d46.unit_scores(m,one,Path('results/h28/axes-s27-31.json'),u); per=d54.d46.median_run_unit_scores(un)[:,0]
print('A011 captions on CustomObstacles, H28:',per[u.index('F2D_CustomObstacles')],'stored',0.35212382400991504)
null=d54.null_draws(m,runs,u)['rank_averaged']['row']; print('A078 median of 10,000 draws',np.median(null),'stored',old['readings']['rank_averaged']['null']['quantiles']['50'],'max',null.max(),'stored',old['readings']['rank_averaged']['null']['max'])
