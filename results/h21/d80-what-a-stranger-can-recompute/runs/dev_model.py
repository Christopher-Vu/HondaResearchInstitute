"""D80: SimLingo's dev pool (seeds 24 to 26) from the committed route plans, an audit's list of ids and the infraction log's committed groups."""
from pool_of_routes import *
def load(name,p):
    s=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(s); sys.modules[name]=m; s.loader.exec_module(m); return m
def dev():
    es=[]; scored=set(open('results/h21/reaudit-20261122-050757-21391/all-ids.txt').read().split())  # an audit's list of the 593 drives with a result
    for f in ('f2d-all','f2d-h21b-s25','f2d-h21b-s26'):
        for e in json.load(open(f'configs/rollout/{f}.manifest.json')):
            e=dict(e); e.setdefault('pair',e['base_id']); e.setdefault('seed',24)
            if f=='f2d-all': e['base_id']+='-s24'
            es.append(e)
    failed=ids_of('results/h21/j103/axes/b3_infraction.json'); return Model('h21b',[{**e,'failed':e['id'] in failed} for e in es if e['id'] in scored])
