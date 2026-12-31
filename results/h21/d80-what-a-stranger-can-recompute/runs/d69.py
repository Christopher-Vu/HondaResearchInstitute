"""D80: run single shapes of D69 with the committed programs' own seeds, one process, A020, A053, A062, A069, A077."""
import sys,json,time,importlib.util
def load(f):
    s=importlib.util.spec_from_file_location('d69_'+f,f'results/h21/d69-smallest-usable-test/{f}.py'); m=importlib.util.module_from_spec(s); sys.modules[s.name]=m; s.loader.exec_module(m); return m
run,sec=load('run'),load('second')
import numpy as np
stored={'run':json.load(open('results/h21/d69-smallest-usable-test/results.json')),'second':json.load(open('results/h21/d69-smallest-usable-test/second.json'))}
def first(name):
    n=list(run.SHAPES).index(name); t=time.time()
    c=run.count([run.one_try(n,a) for a in range(run.TRIES)]); 
    print('run',name,c==stored['run'][name],json.dumps(c),round(time.time()-t,1),'s',flush=True); return c
def second(name):
    n=list(sec.CELLS).index(name); t=time.time()
    tries=[sec.one_try(n,a) for a in range(sec.TRIES)]
    read=[f for r,f in tries if r is None]
    c={"no_reading":{w:sum(r==w for r,_ in tries) for w in ("cannot trade","too few deals")},"yes":np.sum(read,axis=0).tolist()}
    print('second',name,c==stored['second'][name],json.dumps(c),round(time.time()-t,1),'s',flush=True); return c
job=sys.argv[1]
if job=='A069': first("H29's shape"); second("H29's shape")
elif job=='A053':
    cells={f"1 seeds, 2 types, {p} pairs":first(f"1 seeds, 2 types, {p} pairs") for p in run.PAIRS}
    print('A053 30% link, one seed, two types:',run.size_cell(cells,1,2,2))
else:
    s,t,kind,lab={'A020':(3,3,4,'20%'),'A062':(6,3,4,'20%'),'A077':(3,5,6,'50%')}[job]
    now={f"{s} seeds, {t} types, {p} pairs":second(f"{s} seeds, {t} types, {p} pairs") for p in sec.SIZES if sec.is_run(s,t,p)}
    print(job,lab,'pairs together:',sec.smallest(now,s,t,kind))
