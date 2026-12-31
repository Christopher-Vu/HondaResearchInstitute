"""D80: single cells of D76 to D79 with the committed programs' own seeds, one process, each compared with the stored cell. made_up_cells.py OUT JOB CELLS, from the root of an export."""
from studies import *
job,args=sys.argv[2],sys.argv[3:]; W=Path(sys.argv[1]); t0=time.time()
def same(a,b): 
    a,b=json.loads(json.dumps(a)),json.loads(json.dumps(b)); 
    if isinstance(a,dict): return {k:same(a[k],b.get(k)) for k in a if same(a[k],b.get(k)) is not True} or True
    return True if a==b else (True if isinstance(a,float) and b is not None and abs(a-b)<1e-12 else [a,b])
def say(*x): print(*x,f'[{time.time()-t0:.0f} s]',flush=True)
if job=='d77':
    r=load(D77,'run'); st=stored(D77,'results'); mk=r.price_makings(st['price_leaves'])
    for a in args:
        s,p=map(int,a.split('|')); plan=r.price_plan(s,10,p)
        curve=np.mean([r.price_planting(plan,mk,.6,n) for n in range(r.planting_pools(p))],0); planted=[r.d76.planted_links(c) for c in curve]
        tr=[r.price_try(plan,mk,.6,planted,n) for n in range(r.PRICE_TRIES)]; tr={k:np.array([x[k] for x in tr]) for k in tr[0]}
        for f,form in enumerate(r.FORMS):
            c=r.price_counts(tr,f,planted[f]); old=st['price']['cells'][form][r.title((s,10),p)]
            say(a,form,'same as stored:',same(c,old),'clean',[x['clean'] for x in c['no_lead']],'found',[x['found'] for x in c['lead']],'covered no lead',[x['covered'] for x in c['no_lead']],'yes',[x['yes'] for x in c['no_lead']])
if job=='d77deal':
    r=load(D77,'run'); st=stored(D77,'results'); r.price_leaves=lambda folder: st['price_leaves']
    out=[x for b in range(8) for x in r.d69_part(None,0,b)]; read=np.array([x['readable'] for x in out]); sh=np.array([x['shares'] for x in out])
    yes=[int(((sh[:,n]<=r.d63.LEVEL)&read).sum()) for n in range(3)]
    say('H29 shape tries',r.D69_TRIES,'unread',int((~read).sum()),'yes',yes,'stored',st['d69']['cells']["H29's shape"],'whole pairs share',yes[2]/1600)
if job=='d77second':
    s=load(D77,'second'); st=stored(D77,'second'); c=s.Cell(s.CAPTIONS,1,320); m=st['mean m']
    planted=s.planted_links(np.mean([s.planting_scores(c,m,n) for n in range(400)],0))
    a=np.array([s.price_try(c,m,planted,n) for n in range(2000)])
    for name,x,old in (('first 1000',a[:1000],st['price']["captions' form|1|320"]),('added',a[1000:],st['added']['more tries']["captions' form|1|320"])):
        k=s.price_counts(x,planted); say(name,'same as stored:',same(k,old),k['clean'])
def price_first(study,key,todo):
    r=load(study,'run'); d=r if study==D78 else r.d78; st=stored(study,'results')
    for a in todo:
        a,*names=a.split(';'); s,p=map(int,a.split('|')); place=r.price_place(s,p)
        pl=np.array([d.one_planting(place,n)['scores'] for n in range(d.planting_pools(p))]); allc=d.price_cells(pl.mean(0),**({} if study==D78 else {'side_line':False}))
        extra='extra' in names; names=[n for n in names if n!='extra']; cells={n:allc[n] for n in allc if n in names}; assert len(cells)==len(names),(list(allc),names)
        tr=[d.one_try(place,cells,n) for n in range(3000 if extra else 1000)]
        def g(x): return {k:np.array([y[k] for y in x]) for k in x[0]}
        old=(st['question_1']['sizes'] if study==D78 else st['part_2']['price']['sizes'])
        for n in cells:
            c=d.counted(g(tr[:1000]),cells,n,pl,1); o=old[d.d77.title((s,10),p)]['cells'][n]
            say(study[:3],a,n,'same as stored:',same(c,o),'clean',c['clean'],'named',c['as_is'],'mean lead',round(c['mean_lead'],4),'covered',c['covered'])
            if extra: say('   further 2000 tries clean:',d.counted(g(tr[1000:]),cells,n,pl,1)['clean'])
def pools_first(study,todo):
    r=load(study,'run'); d=r if study==D78 else r.d78; st=stored(study,'results')
    for a in todo:
        a,*names=a.split(';'); num=d.TESTS.index(a); place=r.pool_place(num)
        pl=np.array([d.one_planting(place,n)['scores'] for n in range(d.POOL_PLANTING)]); allc=d.pool_cells(num,pl.mean(0)); cells={n:allc[n] for n in names}
        tr=[d.one_try(place,cells,n) for n in range(d.POOL_TRIES)]; tr={k:np.array([y[k] for y in tr]) for k in tr[0]}
        old=(st['question_2'] if study==D78 else st['part_2']['pools'])['cells'][a]
        for n in cells:
            c=d.counted(tr,cells,n,pl,2); say(study[:3],a,n,'same as stored:',same(c,old[n]),'named',c['as_is'],'moved',c['moved'],'share of captions',c['as_is']['captions']/c['tries'],c['moved']['captions']/c['tries'])
def cells_second(study,todo):
    s=load(study,'second'); d=s if study==D78 else s.d78; st=stored(study,'second'); global t0
    for a in todo:
        a,*names=a.split(';'); cell=s.cells()[a] if study==D78 else s.cells()[a][1]; plant=(lambda n:s.planting_scores(cell,n)) if study==D78 else (lambda n:s.planting_scores(a,n))
        curves=np.array([plant(n) for n in range(cell.planting)]).mean(0); links=d.all_links(cell,curves); cols=[d.column(*l) for l in cell.leads]
        keep=[l if c in names else None for l,c in zip(links,cols)]; assert sum(c in names for c in cols)==len(names),cols
        tr=[s.one_try(cell if study==D78 else a,keep,n) for n in range(cell.tries)]; lead=np.array([x[0] for x in tr]); whole=np.array([x[1] for x in tr],float)
        for n in names:
            i=cols.index(n); f={'links':links[i]}
            if study==D79: 
                sc=lead[:,i,s.FIELDS.index('tree score')]; f|={'tree score':float(sc.mean()),'tree score, middle 95%':np.percentile(sc,[2.5,97.5]).tolist()}
            f|=d.lead_counts(lead[:,i,:5],whole[:,0]==1,cell.leads[i][2]); 
            say(study[:3],'second',a,n,'same as stored:',same(f,st['cells'][a]['leads'][n]),{k:f[k] for k in ('as it is','moved','mean','tries')},f.get('tree score, middle 95%'))
if job=='d78': price_first(D78,None,args)
if job=='d79': price_first(D79,None,args)
if job=='d78pool': pools_first(D78,args)
if job=='d79pool': pools_first(D79,args)
if job=='d78second': cells_second(D78,args)
if job=='d79second': cells_second(D79,args)
if job=='d79lean':
    r=load(D79,'run'); d=r.d78; st=stored(D79,'results'); vals=[]
    for num,name in enumerate(d.TESTS):
        links=st['part_2']['pools']['cells'][name]; col=r.lean_names(num)[0]; place=r.pool_place(num)
        cells=r.d78s_cells({col:d.pool_cells(num,r.ANY_CURVES)[col]},links)
        free=[]
        for n in range(d.POOL_TRIES):
            lead,low,high=r.lean_try(place,cells,n)['leads'][0]; free.append((low+high)/2-lead)
        vals.append(float(np.mean(free))); say('d79 lean',name,col,vals[-1],'stored',st['part_3']['the new lists']['nested']['by_pool'][name]['free'])
    say('average over the six pools',np.mean(vals),'stored',st['part_3']['the new lists']['nested']['S'])
if job=='d76':
    r=load(D76,'run'); st=stored(D76,'results'); cell=r.Cell(0,6,5,400) if not hasattr(r,'MAIN') else r.Cell(r.MAIN,6,5,400); key='6 seeds, 5 types, 400 pairs'; old=st['cells'][key]
    planted=[x['link'] for x in old['lead']]; tr=[r.one_try(cell,planted,n) for n in range(1000)]
    tr={k:np.array([x[k] for x in tr]) for k in tr[0]}; c=r.cell_counts(tr,planted); say('d76 first',key,'same as stored:',same(c,old),'clean',[x['clean'] for x in c['no_lead']])
if job=='d76second':
    import tempfile
    s=load(D76,'second'); st=stored(D76,'second'); f=W/'parts'/'d76second'; f.mkdir(parents=True,exist_ok=True); cell=s.Cell('main',1,10,200)
    s.plant(f,cell); [s.count(f,cell,n) for n in range(4)]; c=s.cell_counts(f,cell); old=st['cells']['main-1-10-200']; say('d76 second',same(c,old),c['equal strong']['inside'])
