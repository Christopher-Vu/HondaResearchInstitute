"""Own script on committed files: which drives failed is read from the union of a row's committed groups."""
import sys,json,importlib.util
from pathlib import Path
import numpy as np
sys.path[:0]=['results/h21/rescore-final','results/h21/chance-floor']
from score_views import *
def ids_of(path): return {r for run in read_axes(Path(path)) for a in run for r in a}
def pool(manifests,groups,scored=None):
    m=[e for p in manifests for e in json.load(open(f'configs/rollout/{p}.manifest.json'))]
    failed=set().union(*(ids_of(g) for g in groups)); assert failed<={e['id'] for e in m},sorted(failed-{e['id'] for e in m})[:5]
    return Model('p',[{**e,'failed':e['id'] in failed} for e in m if scored is None or e['id'] in scored])
def row(model,weights,path,units): return model_row_scores(model,weights,read_axes(Path(path)),units)
H27=lambda s:[f'f2d-h27-s{x}' for x in s]
