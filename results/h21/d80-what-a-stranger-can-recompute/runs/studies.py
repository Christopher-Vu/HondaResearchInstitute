import sys,json,time,importlib.util
from pathlib import Path
import numpy as np
def load(study,f):
    name=f"{study.split('-')[0]}_{f}_r4"
    s=importlib.util.spec_from_file_location(name,f'results/h21/{study}/{f}.py'); m=importlib.util.module_from_spec(s); sys.modules[s.name]=m; s.loader.exec_module(m); return m
def stored(study,f): return json.load(open(f'results/h21/{study}/{f}.json'))
D76,D77,D78,D79='d76-price-of-a-clean-answer','d77-scatter-of-leads','d78-captions-against-a-tree','d79-nested-lists-like-the-real-ones'
