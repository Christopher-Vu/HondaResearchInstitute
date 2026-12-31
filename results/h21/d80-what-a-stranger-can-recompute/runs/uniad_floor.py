"""D80, UniAD's random floor and one share from the totals 16, 11 and 837, which stand only in Markdown: M025, A070. Run from the root of an export."""
import sys,time,numpy as np
sys.path.insert(0,'results/h21/chance-floor'); import chance as C
t=time.time(); g=C.uniad_synthetic_gaps(); f=C.method_free_floor(g,100000,0)
print('M025 floor',f['best_size'],f['best_size_mean'],'printed 0.031', round(time.time()-t))
s={z:C.random_floor_scores(g[:1],z,100000,0) for z in C.floor_sizes(g.shape[1])[0]}
sh={z:C.share_at_or_above(x,0.11) for z,x in s.items()}; b=max(sh,key=sh.get); print('A070 share at 0.11',b,sh[b],'printed 0.15%',round(time.time()-t))
