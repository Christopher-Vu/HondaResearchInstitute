"""D78's and D79's own parts for the made-up pools of H29, SimLingo's test pool and UniAD, one after the other, and their own counts
beside the stored ones: M085, M086, M088, M089, A057 and the first half of M087. made_up_pools.py d78|d79 OUT, from the root of an export."""
import sys, importlib.util, time, json
from pathlib import Path
which=sys.argv[1]; path={'d78':'results/h21/d78-captions-against-a-tree/run.py','d79':'results/h21/d79-nested-lists-like-the-real-ones/run.py'}[which]
s=importlib.util.spec_from_file_location(which,path); d=importlib.util.module_from_spec(s); sys.modules[which]=d; s.loader.exec_module(d)
d78=d if which=='d78' else d.d78
folder=Path(sys.argv[2],f'parts-{which}').resolve(); folder.mkdir(exist_ok=True)
r=json.load(open(Path(path).parent/'results.json')); stored=(r['question_2'] if which=='d78' else r['part_2']['pools'])['cells']
for n in (4,5,3):
    t=time.time()
    for stage in (d78.pool_plant_parts(n),d78.pool_count_parts(n)):
        for p in stage:
            if not d78.file_of(folder,p).exists(): d78.d77.run_part(p,folder)
    found=json.loads(json.dumps(d78.pool_counts(folder,n))); name=d78.title(n); same=found==stored[name]
    print(which,name,'seconds',round(time.time()-t),'all cells equal the stored ones, digit for digit:',same,flush=True)
    if not same:
        for k in found:
            if found[k]!=stored[name][k]: print('  differs',k,{x:(found[k].get(x),stored[name][k].get(x)) for x in found[k] if found[k].get(x)!=stored[name][k].get(x)})
    for k,c in found.items():
        if 'same score' in k or 'lead +0.05' in k: print('  ',k,'as_is',c.get('as_is'),'moved',c.get('moved'),'too large',c.get('exaggeration',{}).get('factor'),flush=True)
