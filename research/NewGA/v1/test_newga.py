from pathlib import Path
import sys,json,numpy as np
P=Path(r'D:\OneDrive\Project\Cyletix-Keyboard\research\NewGA\v1');sys.path.insert(0,str(P))
from model import *
import search
c=json.loads((P/'config.json').read_text(encoding='utf-8'));g=geometry(c)
for arc,ps in zip(g['arcs'],g['points']):
 center,r,lo,hi=arc
 for p in ps:assert abs(np.linalg.norm(p-center)-r)<1e-10
 assert abs(ps[1][1]-.7)<1e-12
print('Circle anchors',[(list(map(float,a[0])),a[1]) for a in g['arcs']])
seeds=json.loads((P/'seeds.json').read_text(encoding='utf-8'))
for t in c['tracks']:
 for cap in c['budgets']:
  for s in seeds:
   p=repair(np.array(s['p']),cap,t);assert valid(p,cap,t),(t,cap,s['name'])
rng=np.random.default_rng(1)
for track in c['tracks']:
 for cap in [2,3,6,12,26]:
  p=anchor(track);q=p.copy()
  for _ in range(100):
   p=search.mutate(p,rng,cap,track);q=search.crossover(p,q,rng,cap,track);assert valid(p,cap,track) and valid(q,cap,track)
# Compare vectorized evaluator with independent scalar loop on random sequences.
a=rng.choice(FREE,(7,32));w=np.ones(7)/7;p=repair(np.array(seeds[-1]['p']),12,'semicolon_home')
v,load,repeat=metrics(p,a,w,g,4)
vals=[];loads=[];reps=[]
for sample in a:
 last=list(range(30,38));raw=erg=post=sf=sh=same=0.;counts=np.zeros(8);prev=None
 for ti,ch in enumerate(sample):
  pos=p[ch];f=FINGER[pos];h=HAND[pos]
  if ti>=4:
   raw+=g['raw'][last[f],pos];erg+=g['move'][last[f],pos];post+=g['posture'][pos];counts[f]+=1
   sf+=FINGER[prev]==f and prev!=pos;sh+=HAND[prev]==h;same+=prev==pos
  last[f]=pos;prev=pos
 vals.append([raw/28,erg/28,post/28,sf/28,sh/28]);loads.append(counts/28);reps.append(same/28)
expect=np.mean(vals,axis=0);l=np.mean(loads,axis=0)
assert np.allclose(v[:5],expect) and np.allclose(load,l) and abs(v[-1]-abs(sum(l[:4])-sum(l[4:])))<1e-12
assert abs(repeat-np.mean(reps))<1e-12
# Same-key repeats are diagnostic, not same-finger-different-key penalties.
a=np.full((1,8),BASE.index('a'));v,_,rr=metrics(IDENT,a,np.ones(1),g,1);assert v[0]==0 and v[3]==0 and rr==1 and v[2]>0
print('PASS: 1290 seed constraints; crossover/mutation; circle; independent per-finger recurrence; repeated key separation')
