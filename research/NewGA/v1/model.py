"""NewGA-1 desktop circular-arc model and auditable raw metrics."""
import math
import numpy as np
BASE='qazwsxedcrfvtgbyhnujmik,ol.p;/'
IDENT=np.arange(30,dtype=np.int16)
XY=np.array([(i//3+[0,24/94,71/94][i%3],i%3) for i in range(30)])
GROUPS=[[0,1,2],[3,4,5],[6,7],[8,9,10,11,12,13,14],[15,16,17,18,19,20],[21,22,23],[24,25,26],[27,28,29]]
HOME=np.array([1,4,7,10,19,22,25,28])
FINGER=np.empty(30,dtype=int)
for i,g in enumerate(GROUPS):FINGER[g]=i
HAND=(FINGER>=4).astype(int)
FREE=np.array([i for i,c in enumerate(BASE) if c.isalpha()])
METRICS=['raw_move','ergo_move','posture','same_finger_different_key','same_hand','hand_imbalance']

def circle(points):
    a,b,c=np.array(points,float)
    center=np.linalg.solve(2*np.array([b-a,c-a]),np.array([b@b-a@a,c@c-a@a]))
    radius=float(np.linalg.norm(a-center));angles=np.unwrap(np.arctan2(np.array(points)[:,1]-center[1],np.array(points)[:,0]-center[0]))
    # Choose the arc from first to third passing through the middle point.
    if not min(angles[0],angles[2])-1e-10<=angles[1]<=max(angles[0],angles[2])+1e-10:raise ValueError('Invalid ordered circular control points')
    return center,radius,float(min(angles[0],angles[2])),float(max(angles[0],angles[2]))

def geometry(config):
    arcs=[];points=[]
    for start,control,end in [('a','d','v'),('n','k',';')]:
        ps=[XY[BASE.index(x)].copy() for x in (start,control,end)]
        ps[1][1]=1.5-config['arc']['control_height_from_bottom']
        arcs.append(circle(ps));points.append(ps)
    allxy=np.vstack([XY,XY[HOME]])
    raw=np.linalg.norm(allxy[:,None]-XY[None,:],axis=2)
    move=np.zeros_like(raw);reach=np.zeros(30);wt=config['arc']['tangential_weight'];wr=config['arc']['radial_weight']
    def polar(p,c,r,lo,hi):
        theta=math.atan2(p[1]-c[1],p[0]-c[0]);mid=(lo+hi)/2
        theta+=2*math.pi*round((mid-theta)/(2*math.pi))
        return theta,float(np.linalg.norm(p-c))-r
    for j in range(30):
        center,r,lo,hi=arcs[HAND[j]];t2,n2=polar(XY[j],center,r,lo,hi)
        reach[j]=math.hypot(wt*r*(t2-np.clip(t2,lo,hi)),wr*n2)
        for i in range(38):
            t1,n1=polar(allxy[i],center,r,lo,hi)
            delta=abs(t2-t1);delta=min(delta,2*math.pi-delta)
            move[i,j]=math.hypot(wt*max(0,r+(n1+n2)/2)*delta,wr*(n2-n1))
    prof=np.array([config['proficiency'][s] for s in ['pinky','ring','middle','index','index','middle','ring','pinky']])
    posture=(config['arc']['base_press_cost']+config['arc']['static_reach_weight']*reach)/prof[FINGER]
    move/=prof[FINGER][None,:]
    return {'raw':raw,'move':move,'posture':posture,'reach':reach,'arcs':arcs,'points':points}

def metrics(p,samples,row_weights,g,warmup):
    positions=p[samples];nf=len(samples);last=np.tile(np.arange(30,38),(nf,1));ids=np.arange(nf)
    raw=np.zeros(nf);ergo=np.zeros(nf);posture=np.zeros(nf)
    counts=np.zeros((nf,8));repeat=np.zeros(nf);samekey=np.zeros(nf);samehand=np.zeros(nf)
    prev=None;prevfinger=None;prevhand=None;transitions=0
    for t in range(samples.shape[1]):
        target=positions[:,t];finger=FINGER[target];h=HAND[target];previous=last[ids,finger]
        if t>=warmup:
            raw+=g['raw'][previous,target];ergo+=g['move'][previous,target];posture+=g['posture'][target];counts[ids,finger]+=1
            if t>0:
                repeat+=(finger==prevfinger)&(target!=prev);samekey+=(target==prev);samehand+=(h==prevhand);transitions+=1
        last[ids,finger]=target;prev=target;prevfinger=finger;prevhand=h
    length=samples.shape[1]-warmup;load=row_weights@counts/length
    result=np.array([row_weights@raw/length,row_weights@ergo/length,row_weights@posture/length,row_weights@repeat/max(1,transitions),row_weights@samehand/max(1,transitions),abs(load[:4].sum()-load[4:].sum())])
    return result,load,float(row_weights@samekey/max(1,transitions))

def objective(values,baseline,weights):
    normalized=values/np.maximum(baseline,1e-9)
    normalized[-1]=values[-1] # balance is an absolute fraction; avoid dividing by nearly balanced QWERTY.
    return float(normalized@weights)

def anchor(track):
    p=IDENT.copy()
    if track=='semicolon_p':p[27],p[28]=p[28],p[27]
    return p

def valid(p,cap,track):
    a=anchor(track)
    return len(p)==30 and len(set(map(int,p)))==30 and min(p)==0 and max(p)==29 and all(p[i]==a[i] for i,c in enumerate(BASE) if not c.isalpha()) and np.count_nonzero(p!=IDENT)<=cap

def repair(p,cap,track):
    q=np.array(p,dtype=np.int16).copy();a=anchor(track)
    for i,c in enumerate(BASE):
        if not c.isalpha():
            j=int(np.where(q==a[i])[0][0]);q[i],q[j]=q[j],q[i]
    while np.count_nonzero(q!=IDENT)>cap:
        movable=[i for i in FREE if q[i]!=a[i]]
        if not movable:return a.copy()
        # Restore a complete relative cycle, keeping a valid permutation.
        start=movable[-1];i=start
        while True:
            target=a[i];j=int(np.where(q==target)[0][0]);q[i],q[j]=q[j],q[i]
            if j==start or q[j]==a[j]:break
            i=j
    return q

def physical(p):
    s=['']*30
    for i,j in enumerate(p):s[j]=BASE[i]
    return [''.join(s[i::3]) for i in range(3)]
