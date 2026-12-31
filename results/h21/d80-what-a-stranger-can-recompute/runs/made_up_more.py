"""D79: line 6 of part 1 in the first program (doses, then knows, every tree and kind) and in the second (dose, then planted), and the second program's cell for
SimLingo's test pool: A021 and the second half of M087. made_up_more.py first|planted|cell OUT, from the root of an export."""
import sys, importlib.util, time, json, numpy as np
from pathlib import Path
F=Path('results/h21/d79-nested-lists-like-the-real-ones')
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); sys.modules[n]=m; s.loader.exec_module(m); return m
what=sys.argv[1]
if what=='first':
    d=load('d79',F/'run.py'); folder=Path(sys.argv[2],'parts-d79').resolve(); folder.mkdir(exist_ok=True); st=json.load(open(F/'results.json'))['part_1']['lines']
    for tree in range(3):
        for kind in range(2):
            t=time.time()
            for p in (d.part_name('doses',tree,kind),d.part_name('knows',tree,kind)):
                if not d.file_of(folder,p).exists(): d.d77.run_part(p,folder)
            leads=d.gathered(folder,[d.part_name('knows',tree,kind)])['leads']
            share=[float(d.d76.above_zero(leads[:,:,s,1]).mean()) for s in (0,1)]
            print('first program',d.d77.LABELS[tree],d.LISTS[kind],'found, both know',share[1],'stored',st[d.LISTS[kind]]['6']['measures']['both know, +0.05']['made_up'][tree],'seconds',round(time.time()-t),flush=True)
else:
    s=load('d79s',F/'second.py'); folder=Path(sys.argv[2],'parts-d79-second').resolve(); folder.mkdir(exist_ok=True); st=json.load(open(F/'second.json'))
    if what=='planted':
        for n,shape in enumerate(s.SHAPES):
            t=time.time(); s.dose_part(folder,'',shape); s.planted_part(folder,'',shape); part=s.d77.load(folder,f'planted {shape}')
            for a,kind in enumerate(s.KINDS_OF_LISTS): print('second program',shape,kind,'found, both know',float((part['captions'][:,a,1]/s.PLANT_TRIES).mean()),'stored',st['part 1'][kind]['lines']['6 lead of 0.05, both know']['made up'][n],'seconds',round(time.time()-t),flush=True)
    else:
        t=time.time(); name="SimLingo's test pool"; cell=s.cells()[name][1]
        for b in range(cell.planting//s.PLANT_BLOCK): s.curve_part(folder,'',name,str(b))
        for b in range(cell.tries//s.TRY_BLOCK): s.try_part(folder,'',name,str(b))
        got=json.loads(json.dumps(s.cell_counts(folder,name))); print('second program',name,'equal to the stored cell:',got==st['cells'][name],'seconds',round(time.time()-t))
        for k,v in got['leads'].items():
            if ', 0.0' in k: print('  ',k,v.get('as it is'),v.get('moved'),'stored',st['cells'][name]['leads'][k].get('as it is'),st['cells'][name]['leads'][k].get('moved'))
