import json,time,itertools
from pathlib import Path
import numpy as np
import search,exact
from model import *
HERE=Path(__file__).resolve().parent
def main():
    cfg=json.loads((HERE/'config.json').read_text());g=geometry(cfg);rng=np.random.default_rng(719)
    tested=0;max_error=0.
    for n,L,warm in [(7,17,0),(7,17,1),(7,17,16),(3,1,0),(12,64,16)]:
        samples=rng.choice(FREE,(n,L));weights=rng.random(n);weights/=weights.sum()
        engine=Statistics(samples,weights,g,warm,limit=8)
        for track in cfg['tracks']:
            p=anchor(track)
            for cap in [2,4,8,16,27]:
                for _ in range(10):
                    p=search.mutate(p,rng,cap,track);assert valid(p,cap,track)
                    new=engine.evaluate(p);old=reference_metrics(p,samples,weights,g,warm)
                    for a,b in zip(new,old):
                        np.testing.assert_allclose(a,b,rtol=1e-11,atol=1e-11)
                        max_error=max(max_error,float(np.max(np.abs(np.array(a)-b))))
                    tested+=1
        assert len(engine.subsets)<=8 and len(engine.moves)<=32
    for text in ['qjqj','aaaa','ajsajsa','zzzzjz']:
        samples=np.array([[BASE.index(c) for c in text]])
        for warm in [0,1]:
            a=Statistics(samples,np.ones(1),g,warm).evaluate(IDENT)
            b=reference_metrics(IDENT,samples,np.ones(1),g,warm)
            for x,y in zip(a,b):np.testing.assert_allclose(x,y,atol=1e-12)
    counts={}
    for tr in cfg['tracks']:
        seen=set()
        for p in exact.layouts(4,tr):
            assert valid(p,4,tr);seen.add(tuple(p))
        assert len(seen)==exact.count(4,tr)
        counts[tr]=len(seen)
    sets,_,_=search.dataset(HERE.parent/'v1/data/sample-bank-64.npz',cfg);samples,weights=sets['train']
    layouts=[];p=IDENT.copy()
    for i in range(400):
        p=search.mutate(p,rng,12,'semicolon_home');layouts.append(p)
    old_start=time.perf_counter()
    old=[reference_metrics(p,samples,weights,g,cfg['window_warmup'])[0] for p in layouts]
    old_secs=time.perf_counter()-old_start
    engine=Statistics(samples,weights,g,cfg['window_warmup'])
    begin=time.perf_counter()
    cold=[engine.evaluate(p)[0] for p in layouts];cold_secs=time.perf_counter()-begin
    begin=time.perf_counter()
    warm=[engine.evaluate(p)[0] for p in layouts];warm_secs=time.perf_counter()-begin
    np.testing.assert_allclose(old,cold,rtol=1e-11,atol=1e-11)
    np.testing.assert_allclose(old,warm,rtol=1e-11,atol=1e-11)
    result={'equivalence_cases':tested,'max_absolute_error':max_error,'unique_exact_layouts_H4':counts,
      'benchmark_layouts':len(layouts),'reference_seconds':old_secs,'statistics_cold_seconds':cold_secs,
      'statistics_warm_seconds':warm_secs,'cold_speedup':old_secs/cold_secs,'warm_speedup':old_secs/warm_secs,
      'note':'Single-process same-layout benchmark; not end-to-end multiprocess search throughput.'}
    (HERE/'VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
