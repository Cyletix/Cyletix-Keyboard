"""Training-only live improvements; does not affect search or selection."""
import json
import time
import numpy as np
from model import IDENT, FREE, METRICS, metrics, objective, physical

def winners(state, config, baseline):
    w=np.array(list(config['objectives'].values()))
    return {key: (objective(np.array(row['metrics']),baseline,w), row)
            for key, rows in state['archives'].items()
            for row in [min(rows,key=lambda r:objective(np.array(r['metrics']),baseline,w))]}

def emit_improvements(before, state, config, baseline, samples, row_weights, geometry, stream, job_id):
    groups={}
    for key,(score,row) in winners(state,config,baseline).items():
        previous=before[key][0]
        if score >= previous-1e-12:
            continue
        track,cap=key.split(':')
        entry=groups.setdefault((track,tuple(row['p'])), {'track':track,'row':row,'score':score,'budgets':[]})
        entry['budgets'].append({'cap':int(cap),'previous_score':previous,'new_score':score})
    w=np.array(list(config['objectives'].values()))
    qscore=objective(baseline,baseline,w)
    for entry in groups.values():
        p=np.array(entry['row']['p'])
        values,loads,repeats=metrics(p,samples,row_weights,geometry,config['window_warmup'])
        score=entry['score'];changes=int(np.count_nonzero(p!=IDENT))
        letter_changes=int(np.count_nonzero(p[FREE]!=IDENT[FREE]))
        caps=', '.join(str(b['cap']) for b in entry['budgets'])
        lines=['',f"[NEW BEST / TRAIN] {time.strftime('%H:%M:%S')} job={job_id} completed={state['completed_jobs']} {entry['track']}",
               f"  H budgets: {caps} | changed={changes}, letters={letter_changes}",
               f"  score={score:.8f} (lower is better); QWERTY={qscore:.8f}; vs QWERTY={(1-score/qscore):+.3%}"]
        lines += [f"  H<={b['cap']}: {b['previous_score']:.8f} -> {score:.8f} (gain={b['previous_score']-score:.8f})" for b in entry['budgets']]
        lines += ['  '+' '.join(s[:5])+' | '+' '.join(s[5:]) for s in physical(p)]
        for name,value,q in zip(METRICS,values,baseline):
            suffix=f" vs QWERTY={(1-value/q):+.3%}" if abs(q)>1e-12 else " vs QWERTY=n/a"
            if name in METRICS[3:]:
                lines.append(f"  {name}: {value:.3%} (Q={q:.3%}; delta={(value-q)*100:+.3f} pp)")
            else:
                lines.append(f"  {name}: {value:.6f} (Q={q:.6f};{suffix})")
        lines += [f"  hand_load: L={sum(loads[:4]):.2%} R={sum(loads[4:]):.2%}",
                  "  finger_load [LP LR LM LI | RI RM RR RP]: "+' '.join(f'{v:.2%}' for v in loads),
                  f"  same_key_repeat: {repeats:.3%}",
                  "  Training only; validation/test remain reserved for final export."]
        print('\n'.join(lines),flush=True)
        event={'time':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'job':job_id,'completed_jobs':state['completed_jobs'],
               'track':entry['track'],'budgets':entry['budgets'],'changed':changes,'changed_letters':letter_changes,
               'score_train':score,'qwerty_score_train':qscore,'rows':physical(p),'p':p.tolist(),
               'metrics_train':dict(zip(METRICS,values.tolist())),'qwerty_metrics_train':dict(zip(METRICS,baseline.tolist())),
               'finger_load_train':loads.tolist(),'same_key_repeat_train':repeats}
        stream.write(json.dumps(event,ensure_ascii=False,allow_nan=False)+'\n')
        stream.flush()
    return len(groups)
