"""NewGA-2: resumable desktop genetic search with held-out selection."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ.setdefault(key,'1')
import argparse,concurrent.futures as cf,hashlib,json,math,signal,sys,time
from pathlib import Path
import numpy as np
from model import *
from live_output import winners, emit_improvements
HERE=Path(__file__).resolve().parent

def atomic(path,obj):
    tmp=path.with_suffix(path.suffix+'.tmp')
    with tmp.open('w',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)

def lock(out):
    f=(out/'run.lock').open('a+b')
    if f.tell()==0:f.write(b'0');f.flush()
    f.seek(0)
    if os.name=='nt':
        import msvcrt
        try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:raise RuntimeError('Another process is using this output directory')
    else:
        import fcntl
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
    return f

def dataset(bank,config):
    manifest=json.loads(bank.with_suffix('.manifest.json').read_text(encoding='utf-8'))
    digest=hashlib.sha256(bank.read_bytes()).hexdigest()
    if digest!=manifest['bank_sha256']:raise ValueError('Sample bank hash mismatch')
    sets={};weights=config['corpus_weights'];alphabet=np.array([BASE.index(c) for c in 'abcdefghijklmnopqrstuvwxyz'])
    with np.load(bank,allow_pickle=False) as z:
        for split in ['train','validation','test']:
            ss=[];ww=[]
            for ci,(name,w) in enumerate(weights.items()):
                if w<=0:continue
                a=z[name+'_'+split]
                if split=='train':
                    rng=np.random.default_rng(20260928+ci);a=a[rng.choice(len(a),min(len(a),config['training_windows_per_corpus']),replace=False)]
                ss.append(alphabet[a]);ww.extend([w/len(a)]*len(a))
            sets[split]=(np.vstack(ss).astype(np.int16),np.array(ww)/sum(weights.values()))
    if sets['train'][0].shape[1]<=config['window_warmup']:raise ValueError('Window must exceed warmup')
    return sets,manifest,digest

def compact(p,v):return {'p':list(map(int,p)),'metrics':list(map(float,v))}

def pareto(pool,config,baseline):
    unique={tuple(r['p']):r for r in pool};rows=list(unique.values());kept=[]
    for r in rows:
        v=np.array(r['metrics'])
        if any(np.all(np.array(s['metrics'])<=v+1e-12) and np.any(np.array(s['metrics'])<v-1e-12) for s in rows):continue
        kept.append(r)
    limit=config['archive_per_budget'];w=np.array(list(config['objectives'].values()))
    kept.sort(key=lambda r:objective(np.array(r['metrics']),baseline,w))
    if len(kept)>limit:
        # Retain the default winner and each component extreme, then fill by default score.
        chosen={tuple(kept[0]['p']):kept[0]}
        for i in range(len(METRICS)):
            r=min(kept,key=lambda r:r['metrics'][i]);chosen[tuple(r['p'])]=r
        for r in kept:
            if len(chosen)>=limit:break
            chosen[tuple(r['p'])]=r
        kept=list(chosen.values())[:limit]
    return kept

def init_worker(samples,weights,g,cfg,baseline):
    global WS,WW,WG,WC,WB
    WS,WW,WG,WC,WB=samples,weights,g,cfg,baseline
    signal.signal(signal.SIGINT,signal.SIG_IGN)

def mutate(p,rng,cap,track):
    q=p.copy();i,j=rng.choice(FREE,2,replace=False)
    if rng.random()<.4:
        # Relabel both characters and their anchor positions: feasible support change.
        a=anchor(track);ai,aj=a[i],a[j]
        q[i],q[j]=q[j],q[i];u=int(np.where(q==ai)[0][0]);v=int(np.where(q==aj)[0][0]);q[u],q[v]=q[v],q[u]
    else:q[i],q[j]=q[j],q[i]
    return repair(q,cap,track)

def crossover(a,b,rng,cap,track):
    q=anchor(track);mask=rng.random(len(FREE))<.5;selected=FREE[mask];q[selected]=a[selected]
    used=set(map(int,q[selected]));remaining=[int(x) for x in b[FREE] if x not in used]
    q[FREE[~mask]]=remaining
    return repair(q,cap,track)

def job(track,cap,number,seeds):
    rng=np.random.default_rng(WC['seed']+number);cache={};evaluations=0;hits=0
    weights=np.array(list(WC['objectives'].values()),float)
    profile=(number//(len(WC['budgets'])*len(WC['tracks'])))%4
    if profile==1:weights[:2]*=1.7
    if profile==2:weights[3]*=2
    if profile==3:weights[4:]*=2
    weights/=weights.sum()
    def evaluate(p):
        nonlocal evaluations,hits
        k=tuple(map(int,p))
        if k not in cache:cache[k]=metrics(p,WS,WW,WG,WC['window_warmup'])[0];evaluations+=1
        else:hits+=1
        return objective(cache[k],WB,weights)
    population=[repair(np.array(s),cap,track) for s in seeds]+[anchor(track)]
    target=WC['population']
    while len(population)<target:
        p=population[int(rng.integers(len(population)))].copy()
        if rng.random()<.3:
            ids=rng.choice(FREE,min(cap,len(FREE)),replace=False);p[ids]=rng.permutation(p[ids]);p=repair(p,cap,track)
        for _ in range(int(rng.integers(1,8))):p=mutate(p,rng,cap,track)
        population.append(p)
    population=sorted(population,key=evaluate)[:target]
    for generation in range(WC['generations_per_job']):
        population.sort(key=evaluate);nextpop=[p.copy() for p in population[:4]]
        while len(nextpop)<target:
            if rng.random()<.15:
                p=anchor(track)
                for _ in range(int(rng.integers(2,12))):p=mutate(p,rng,cap,track)
            else:
                a=population[int(rng.integers(max(2,target//2)))];b=population[int(rng.integers(max(2,target//2)))]
                p=crossover(a,b,rng,cap,track) if rng.random()<.65 else a.copy()
                for _ in range(1+int(rng.random()<.3)):p=mutate(p,rng,cap,track)
            nextpop.append(p)
        population=nextpop
        for p in population:evaluate(p)
    champion=min(population,key=evaluate).copy();best_score=evaluate(champion)
    for _ in range(64):
        candidate=mutate(champion,rng,cap,track);score=evaluate(candidate)
        if score<best_score:champion=candidate;best_score=score
    candidates=[compact(np.array(k),v) for k,v in cache.items()]
    candidates.sort(key=lambda r:objective(np.array(r['metrics']),WB,weights))
    # Diverse training elites passed to coordinator, never validation/test driven.
    elites=candidates[:12]
    for i in range(6):elites+=sorted(candidates,key=lambda r:r['metrics'][i])[:2]
    return {'track':track,'cap':cap,'job':number,'evaluations':evaluations,'cache_hits':hits,'candidates':pareto(elites,WC,WB)}

def offer(state,row,track,config,baseline):
    changed=sum(i!=x for i,x in enumerate(row['p']))
    for cap in config['budgets']:
        if cap>=changed:
            key=track+':'+str(cap)
            state['archives'][key]=pareto(state['archives'][key]+[row],config,baseline)

def export(state,sets,g,config,out,full=False):
    weights=np.array(list(config['objectives'].values()));warm=config['window_warmup'];train=state['baseline'];records=[]
    # Test does not enter any ranking. Validation selects from the saved TRAIN frontier.
    valbase=metrics(IDENT,*sets['validation'],g,warm)[0] if full else None
    testbase=metrics(IDENT,*sets['test'],g,warm)[0] if full else None
    evaluated={}
    def calc(p,split):
        k=(split,tuple(p))
        if k not in evaluated:evaluated[k]=metrics(np.array(p),*sets[split],g,warm)
        return evaluated[k]
    for key,rows in state['archives'].items():
        track,cap=key.split(':');chosen=min(rows,key=lambda r:objective(np.array(r['metrics']),np.array(train),weights))
        if full:chosen=min(rows,key=lambda r:objective(calc(r['p'],'validation')[0],valbase,weights))
        p=np.array(chosen['p']);r={'track':track,'budget':int(cap),'changed':int(np.count_nonzero(p!=IDENT)),'changed_letters':int(np.count_nonzero(p[FREE]!=IDENT[FREE])),'rows':physical(p),'p':chosen['p'],'train':chosen['metrics'],'score_train':objective(np.array(chosen['metrics']),np.array(train),weights),'selection':'validation' if full else 'training','retained_frontier_size':len(rows)}
        if full:
            val,_,_=calc(p,'validation');test,loads,repeats=calc(p,'test')
            r.update(validation=val.tolist(),test=test.tolist(),test_finger_load=loads.tolist(),test_same_key_repeat=repeats,test_raw_distance_gain=float(1-test[0]/testbase[0]),score_validation=objective(val,valbase,weights))
        records.append(r)
    report={'version':config['version'],'config':config,'completed_jobs':state['completed_jobs'],'search_seconds':state['search_seconds'],'metrics_order':METRICS,'qwerty_train':train,'qwerty_test':None if testbase is None else testbase.tolist(),'records':records,'warning':'Heuristic best retained candidates, no global optimum or real speed claim; repeated export reuses the same test set.'}
    atomic(out/('results.json' if full else 'progress-results.json'),report)
    lines=['# NewGA-2 桌面布局搜索','',f"状态：{'验证集选型，测试集仅报告' if full else '搜索中，仅训练结果'}；完成任务 {state['completed_jobs']}；搜索小时 {state['search_seconds']/3600:.3f}",'','汉明预算统计全部30物理位置；分号挪到P本身也计改动。不是每个预算均独立全局最优。','', '| 分号位置 | 预算 | 实改 | 训练综合分↓ | 测试原始移动下降 | 保留前沿候选 |','|---|---:|---:|---:|---:|---:|']
    for r in records:
        gain=f"{r['test_raw_distance_gain']:.2%}" if full else '未查看'
        lines.append(f"| {r['track']} | {r['budget']} | {r['changed']} | {r['score_train']:.5f} | {gain} | {r['retained_frontier_size']} |")
    for r in records:
        lines+=['',f"## {r['track']} / H≤{r['budget']}",'','```text',*[' '.join(x[:5])+' | '+' '.join(x[5:]) for x in r['rows']],'```']
        if full:
            lines+=['','测试原始指标（不是实际毫秒）：',*['- '+k+': '+f'{v:.6f}' for k,v in zip(METRICS,r['test'])],'- 八指负荷：'+', '.join(f'{x:.1%}' for x in r['test_finger_load'])]
    (out/('REPORT.md' if full else 'PROGRESS.md')).write_text('\n'.join(lines)+'\n',encoding='utf-8')

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--seed',type=int);ap.add_argument('--hours',type=float,default=8);ap.add_argument('--workers',type=int,default=4);ap.add_argument('--config',type=Path,default=HERE/'config.json');ap.add_argument('--bank',type=Path,default=HERE.parent/'v1/data/sample-bank-64.npz');ap.add_argument('--output',type=Path,default=HERE/'runs/default');ap.add_argument('--export-only',action='store_true');ap.add_argument('--checkpoint-seconds',type=float,default=30);ap.add_argument('--report-seconds',type=float,default=600)
    args=ap.parse_args()
    if args.hours<0 or args.workers<1:ap.error('Invalid time/workers')
    cfg=json.loads(args.config.read_text(encoding='utf-8'));cfg['seed']=args.seed if args.seed is not None else cfg['seed'];out=args.output.resolve();out.mkdir(parents=True,exist_ok=True);held=lock(out)
    if list(cfg['objectives'])!=METRICS:raise ValueError('Objective order mismatch')
    sets,manifest,digest=dataset(args.bank,cfg);g=geometry(cfg);baseline=metrics(IDENT,*sets['train'],g,cfg['window_warmup'])[0]
    signature_prefix=json.dumps(cfg,sort_keys=True)+digest
    code_hashes=''.join(hashlib.sha256((HERE/n).read_bytes()).hexdigest() for n in ['search.py','model.py','reference_model.py','live_output.py'])
    signature=hashlib.sha256((signature_prefix+code_hashes).encode()).hexdigest()
    checkpoint=out/'checkpoint.json'
    if checkpoint.exists():
        state=json.loads(checkpoint.read_text(encoding='utf-8'))
        if state['signature'] !=signature:raise ValueError('Config, bank or code changed. Use new --output; original results are preserved.')
        for key,rows in state['archives'].items():
            track,cap=key.split(':')
            for row in rows:
                p=np.array(row['p'])
                if not valid(p,int(cap),track):raise ValueError('Corrupt checkpoint permutation')
                if not np.allclose(reference_metrics(p,*sets['train'],g,cfg['window_warmup'])[0],row['metrics'],rtol=1e-10,atol=1e-10):raise ValueError('Checkpoint metric mismatch')
        print('Resume',state['completed_jobs'],'jobs',flush=True)
    else:
        state={'signature':signature,'baseline':baseline.tolist(),'archives':{},'next_job':0,'completed_jobs':0,'evaluations':0,'search_seconds':0.,'jobs_by_budget':{}}
        seeds=json.loads((HERE/'seeds.json').read_text(encoding='utf-8'))
        imported=[]
        previous=HERE.parent/'v1/runs/default/checkpoint.json'
        if previous.exists():
            previous_state=json.loads(previous.read_text(encoding='utf-8'))
            imported += [r['p'] for rows in previous_state['archives'].values() for r in rows]
        exact_file=out.parent/'exact/checkpoint.json'
        if exact_file.exists():
            exact_state=json.loads(exact_file.read_text(encoding='utf-8'))
            imported += [r['p'] for r in exact_state.get('best',{}).values()]
        imported=list(dict.fromkeys(tuple(p) for p in imported))
        seeds += [{'p':list(p)} for p in imported]
        atomic(out/'imported-seeds.json',{'layouts':imported,'source':str(previous),'note':'All imported candidates rescored; no old score reused.'})
        print('Imported',len(imported),'candidate layouts; rescoring under NewGA-2.',flush=True)
        memo={}
        for track in cfg['tracks']:
            for cap in cfg['budgets']:
                pool=[]
                for seed in seeds:
                    p=repair(np.array(seed['p']),cap,track);key=tuple(p)
                    if key not in memo:memo[key]=metrics(p,*sets['train'],g,cfg['window_warmup'])[0]
                    pool.append(compact(p,memo[key]))
                state['archives'][track+':'+str(cap)]=pareto(pool,cfg,baseline)
        atomic(checkpoint,state)
    atomic(out/'experiment.json',{'config':cfg,'bank_sha256':digest,'bank_manifest':manifest,'signature':signature,'source_code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
    if args.export_only or args.hours==0:export(state,sets,g,cfg,out,True);return
    stop=False
    def handler(sig,frame):
        nonlocal stop
        stop=True;print('Stopping after active short jobs; checkpoint will be saved.',flush=True)
    signal.signal(signal.SIGINT,handler)
    if hasattr(signal,'SIGTERM'):signal.signal(signal.SIGTERM,handler)
    def save():
        if checkpoint.exists():atomic(out/'checkpoint.previous.json',json.loads(checkpoint.read_text(encoding='utf-8')))
        atomic(checkpoint,state)
    start=time.monotonic();prior=state['search_seconds'];lastsave=start;lastreport=start;pending={};grid=[(t,k) for t in cfg['tracks'] for k in cfg['budgets']]
    executor=cf.ProcessPoolExecutor(max_workers=args.workers,initializer=init_worker,initargs=(*sets['train'],g,cfg,baseline))
    events=(out/'progress.jsonl').open('a',encoding='utf-8')
    live_events=(out/'improvements.jsonl').open('a',encoding='utf-8')
    print('Live output ON: a better default TRAIN score prints layout + metrics; equal/worse results stay quiet.',flush=True)
    try:
        while True:
            if time.monotonic()-start>=args.hours*3600:stop=True
            while not stop and len(pending)<args.workers:
                j=state['next_job'];state['next_job']+=1
                if j%5==0:track,cap=grid[(j//5)%len(grid)]
                else:
                    rng_schedule=np.random.default_rng(cfg['seed']+j)
                    utility=np.array([1e-5+state.get('recent_gain',{}).get(t+':'+str(k),.001) for t,k in grid])
                    track,cap=grid[int(rng_schedule.choice(len(grid),p=utility/utility.sum()))]
                rows=state['archives'][track+':'+str(cap)];f=executor.submit(job,track,cap,j,[r['p'] for r in rows]);pending[f]=j
            if not pending:break
            done,_=cf.wait(pending,timeout=1,return_when=cf.FIRST_COMPLETED)
            for f in done:
                pending.pop(f);answer=f.result()
                previous_winners=winners(state,cfg,baseline)
                for row in answer['candidates']:
                    p=np.array(row['p'])
                    if not valid(p,answer['cap'],answer['track']):raise ValueError('Invalid worker candidate')
                    if not np.allclose(reference_metrics(p,*sets['train'],g,cfg['window_warmup'])[0],row['metrics'],rtol=1e-10,atol=1e-10):raise ValueError('Worker score mismatch')
                    offer(state,row,answer['track'],cfg,baseline)
                state['completed_jobs']+=1;state['evaluations']+=answer['evaluations'];k=answer['track']+':'+str(answer['cap']);state['jobs_by_budget'][k]=state['jobs_by_budget'].get(k,0)+1
                new_winners=winners(state,cfg,baseline)
                gain=max(0.,previous_winners[k][0]-new_winners[k][0])/max(1,answer['evaluations'])
                history=state.setdefault('recent_gain',{})
                history[k]=.8*history.get(k,.001)+.2*gain
                emit_improvements(previous_winners,state,cfg,baseline,*sets['train'],g,live_events,answer['job'])
            now=time.monotonic();state['search_seconds']=prior+now-start
            if now-lastsave>=args.checkpoint_seconds or (stop and done):
                save();events.write(json.dumps({'seconds':state['search_seconds'],'jobs':state['completed_jobs'],'best_train':{k:min(objective(np.array(r['metrics']),baseline,np.array(list(cfg['objectives'].values()))) for r in rows) for k,rows in state['archives'].items()}})+'\n');events.flush();lastsave=now
                print(f"Saved jobs={state['completed_jobs']} unique-within-job evals={state['evaluations']} hours={state['search_seconds']/3600:.3f}",flush=True)
            if now-lastreport>=args.report_seconds:export(state,sets,g,cfg,out);lastreport=time.monotonic()
    finally:
        for f in pending:f.cancel()
        executor.shutdown(wait=True,cancel_futures=True);state['search_seconds']=prior+time.monotonic()-start;save();events.close();live_events.close()
    export(state,sets,g,cfg,out,True);held.close();print('Finished:',out/'REPORT.md',flush=True)

if __name__=='__main__':
    try:main()
    except Exception as exc:print('ERROR:',exc,file=sys.stderr);sys.exit(1)
