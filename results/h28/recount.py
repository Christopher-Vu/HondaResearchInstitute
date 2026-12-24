"""Separate recount: own Jaccard, own pair draws (seed 7, unweighted python sets by multiplicity)."""
import json,os,re,sys,numpy as np,collections
D=os.path.expanduser('~/autoresearch-local/data/results/savio/f2d-h27')
def load(res,axes,cap,t):
    man={e['id']:e for e in json.load(open(res+'/manifest.json'))}
    rt=[json.loads(l) for l in open(res+'/routes.jsonl')]; rt=[r for r in rt if 'success' in r]
    ids=[r['id'] for r in rt]; fail={r['id'] for r in rt if not r['success']}
    units=json.load(open(f'results/h28/read-{t}.json'))['primary_units']
    G=[{i for i in fail if man[i]['role']=='pilot_slice' and u in man[i]['practice_gaps']} for u in units]
    pair=[re.sub(r'-s\d+$','',str(man[i]['pair'])) for i in ids]
    b=[[a['rollouts'] for a in json.load(open(axes+'/b3_behaviour.json'))['axes']]]
    c=[r['axes'] for r in json.load(open(cap))['H25_caption_cluster']]
    return ids,G,pair,b,c
def dedupe(ax):
    out=[]
    for a in ax:
        a=set(a)
        if a not in out: out.append(a)
    return out[:10]
def score(runs,G,w):
    s=[]
    for ax in runs:
        ax=dedupe(ax); tot=0
        for g in G:
            best=acc=0
            for k in range(10):
                if k<len(ax):
                    u=sum(w[i] for i in ax[k]|g); best=max(best,sum(w[i] for i in ax[k]&g)/u if u else 0)
                acc+=best
            tot+=acc/10
        s.append(tot/len(G))
    return float(np.median(s)),s
for t,res,axes in (('s27-31',D+'/res-s27-31all',D+'/axes-s27-31all'),('s27-29',D+'/res3','results/h27/axes3'),('s30-31',D+'/res-s30-31',D+'/axes-s30-31')):
    ids,G,pair,b,c=load(res,axes,f'results/h28/axes-{t}.json',t)
    one=collections.defaultdict(lambda:1)
    cs,per=score(c,G,one); bs,_=score(b,G,one)
    P=sorted(set(pair)); rng=np.random.default_rng(7); d=[]
    for _ in range(600):
        n=collections.Counter(rng.choice(len(P),len(P))); m={P[k]:v for k,v in n.items()}
        w={i:m.get(p,0) for i,p in zip(ids,pair)}
        d.append(score(c,G,w)[0]-score(b,G,w)[0])
    print(t,len(ids),len(P),'pairs',round(cs,4),round(bs,4),round(cs-bs,4),np.round(np.percentile(d,[2.5,97.5]),3),'runs',np.round(per,3),'share>0',np.mean(np.array(d)>0).round(3),flush=True)
