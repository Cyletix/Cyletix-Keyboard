"""Exact sufficient statistics, bounded subset/assignment caches."""
from collections import OrderedDict
from reference_model import *
from reference_model import metrics as reference_metrics

class Statistics:
    def __init__(self,samples,weights,g,warmup,limit=4096):
        self.samples=samples;self.weights=weights;self.g=g;self.warmup=warmup
        self.limit=limit;self.subsets=OrderedDict();self.moves=OrderedDict()
        self.hits=0;self.misses=0
        n,L=samples.shape;self.length=L-warmup
        if not 0<=warmup<L:raise ValueError("Invalid warmup")
        self.unigram=np.bincount(samples[:,warmup:].ravel(),
            weights=np.repeat(weights/self.length,self.length),minlength=30)
        t=max(1,warmup);nt=L-t
        self.pairs=np.bincount((samples[:,t-1:L-1]*30+samples[:,t:]).ravel(),
            weights=np.repeat(weights/max(1,nt),nt),minlength=900).reshape(30,30)
        self.repeat=float(np.trace(self.pairs))
        self.different=self.pairs.copy();np.fill_diagonal(self.different,0)
        self.columns=np.arange(L)
    def transfer(self,chars):
        if chars in self.subsets:
            self.hits+=1;self.subsets.move_to_end(chars);return self.subsets[chars]
        self.misses+=1
        lookup=np.zeros(30,bool);lookup[list(chars)]=True
        mask=lookup[self.samples]
        last=np.maximum.accumulate(np.where(mask,self.columns,-1),axis=1)
        previous=np.full_like(last,-1);previous[:,1:]=last[:,:-1]
        selected=mask.copy();selected[:,:self.warmup]=False
        rows,cols=np.nonzero(selected);prev=previous[rows,cols]
        src=np.where(prev<0,30,self.samples[rows,np.maximum(prev,0)])
        dst=self.samples[rows,cols]
        counts=np.bincount(src*30+dst,weights=self.weights[rows]/self.length,minlength=930)
        nz=np.flatnonzero(counts)
        value=(nz//30,nz%30,counts[nz])
        self.subsets[chars]=value
        if len(self.subsets)>self.limit:self.subsets.popitem(last=False)
        return value
    def finger_move(self,p,f,chars):
        # Unaffected fingers reuse their complete movement contribution.
        key=(f,chars,tuple(map(int,p[list(chars)])))
        if key in self.moves:
            self.moves.move_to_end(key);return self.moves[key]
        src,dst,freq=self.transfer(chars)
        extended=np.append(p,30+f);a=extended[src];b=p[dst]
        value=(float(freq@self.g["raw"][a,b]),float(freq@self.g["move"][a,b]))
        self.moves[key]=value
        if len(self.moves)>self.limit*4:self.moves.popitem(last=False)
        return value
    def evaluate(self,p):
        finger=FINGER[p];hand=HAND[p]
        raw=ergo=0.
        for f in range(8):
            chars=tuple(int(i) for i in FREE if finger[i]==f)
            a,b=self.finger_move(p,f,chars);raw+=a;ergo+=b
        load=np.bincount(finger,weights=self.unigram,minlength=8)
        vals=np.array([raw,ergo,self.unigram@self.g["posture"][p],
            self.different[finger[:,None]==finger[None,:]].sum(),
            self.pairs[hand[:,None]==hand[None,:]].sum(),abs(load[:4].sum()-load[4:].sum())])
        return vals,load,self.repeat

_ENGINES=OrderedDict()
def metrics(p,samples,row_weights,g,warmup):
    key=(id(samples),id(row_weights),id(g),warmup)
    if key not in _ENGINES:
        _ENGINES[key]=Statistics(samples,row_weights,g,warmup)
        if len(_ENGINES)>3:_ENGINES.popitem(last=False)
    _ENGINES.move_to_end(key)
    return _ENGINES[key].evaluate(p)
