"""Deterministic exhaustive training optimization up to a Hamming budget."""
import argparse,itertools,json,hashlib,time,signal,math
from pathlib import Path
import numpy as np
from model import *
from search import dataset,atomic,lock
HERE=Path(__file__).resolve().parent

def layouts(cap,track):
    if track=='semicolon_home':
        yield IDENT.copy()
        for k in range(2,min(cap,26)+1):
            for ids in itertools.combinations(map(int,FREE),k):
                for dest in itertools.permutations(ids):
                    if any(a==b for a,b in zip(ids,dest)):continue
                    p=IDENT.copy();p[list(ids)]=dest;yield p
    else:
        other=[int(i) for i in FREE if i!=27]
        for k in range(1,min(cap-1,26)+1):
            for selected in itertools.combinations(other,k-1):
                ids=(27,)+selected;destinations=(28,)+selected
                for dest in itertools.permutations(destinations):
                    if any(a==b for a,b in zip(ids,dest)):continue
                    p=IDENT.copy();p[28]=27;p[list(ids)]=dest;yield p

def count(cap,track):
    d=[1,0]
    for k in range(2,27):d.append((k-1)*(d[-1]+d[-2]))
    if track=='semicolon_home':return sum(math.comb(26,k)*d[k] for k in range(min(cap,26)+1))
    return sum(math.comb(25,k-1)*(d[k]+d[k-1]) for k in range(1,min(cap-1,26)+1))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--max-h',type=int,default=4)
    ap.add_argument('--hours',type=float,default=8);ap.add_argument('--output',type=Path,default=HERE/'runs/default/exact')
    args=ap.parse_args()
    if not 2<=args.max_h<=6 or args.hours<0:ap.error('max-h must be 2..6, hours nonnegative')
    cfg=json.loads((HERE/'config.json').read_text());g=geometry(cfg)
    sets,_,digest=dataset(HERE.parent/'v1/data/sample-bank-64.npz',cfg);s,w=sets['train']
    baseline=metrics(IDENT,s,w,g,cfg['window_warmup'])[0];weights=np.array(list(cfg['objectives'].values()))
    out=args.output;out.mkdir(parents=True,exist_ok=True);held=lock(out)
    signature=hashlib.sha256((json.dumps(cfg,sort_keys=True)+digest+str(args.max_h)+''.join(hashlib.sha256((HERE/n).read_bytes()).hexdigest() for n in ['model.py','reference_model.py','exact.py'])).encode()).hexdigest()
    cp=out/'checkpoint.json'
    state=json.loads(cp.read_text()) if cp.exists() else {'signature':signature,'next':{},'best':{},'complete':False}
    if state['signature']!=signature:raise ValueError('Exact config/code changed: use a new output directory')
    for key,row in state['best'].items():
        tr,h=key.split(':');p=np.array(row['p'])
        if not valid(p,int(h),tr) or not np.allclose(reference_metrics(p,s,w,g,cfg['window_warmup'])[0],row['metrics'],rtol=1e-10,atol=1e-10):raise ValueError('Invalid exact checkpoint')
    if state['complete']:print('Exact search already complete:',cp,flush=True);return
    stopping=False
    def stop(sig,frame):
        nonlocal stopping
        stopping=True
    signal.signal(signal.SIGINT,stop)
    start=time.monotonic();saved=start
    try:
        for track in cfg['tracks']:
            total=count(args.max_h,track);cursor=state['next'].get(track,0)
            print(f'Exact {track} H<={args.max_h}: {cursor}/{total}',flush=True)
            for index,p in enumerate(itertools.islice(layouts(args.max_h,track),cursor,None),cursor):
                if stopping or time.monotonic()-start>=args.hours*3600:break
                v=metrics(p,s,w,g,cfg['window_warmup'])[0];score=objective(v,baseline,weights);h=int(np.count_nonzero(p!=IDENT))
                improved=[]
                for cap in range(max(2,h),args.max_h+1):
                    key=track+':'+str(cap)
                    if key not in state['best'] or score<state['best'][key]['score']:
                        state['best'][key]={'p':p.tolist(),'metrics':v.tolist(),'score':score};improved.append(cap)
                if improved:
                    actual=reference_metrics(p,s,w,g,cfg['window_warmup'])[0]
                    if not np.allclose(actual,v,rtol=1e-10,atol=1e-10):raise ValueError('Exact score disagreement')
                    print(f"EXACT BEST {track} H={improved} score={score:.8f} rows={physical(p)} metrics={dict(zip(METRICS,map(float,v)))}",flush=True)
                state['next'][track]=index+1
                now=time.monotonic()
                if now-saved>=30:
                    atomic(cp,state);print(f'Exact saved {track}: {index+1}/{total}',flush=True);saved=now
            if state['next'].get(track,0)!=total:break
        state['complete']=all(state['next'].get(t,0)==count(args.max_h,t) for t in cfg['tracks'])
    finally:atomic(cp,state);held.close()
    lines=['# NewGA-2 small-budget exact search','',f"Complete: {state['complete']}. Global training optimum only when complete.",'']
    for key,r in state['best'].items():
        lines += ['## '+key,'','Score: '+str(r['score']),'',chr(96)*3+'text',*physical(np.array(r['p'])),chr(96)*3]
    (out/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
    print('Exact finished; complete=',state['complete'],flush=True)
if __name__=='__main__':main()
