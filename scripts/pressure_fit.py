"""Fit public response and cost of checking. No counterfactual labels from future games."""
from pressure_history import rows,samples
from pressure_features import features,observation
from flop_accounting import *
from scipy.special import expit
from scipy.optimize import minimize

def events(line):
    for st,moves in zip([0,3,4,5],line.split('/')):
        for j,m in enumerate(re.findall('r[0-9]+|c|f',moves)):
            yield ((int(st==0)+j)%2,st,dict(f=0,c=1,r=2)[m[0]])

def learn(data,logistic):
    X=np.asarray([r[0] for r in data])
    y=np.asarray([r[1] for r in data])
    test=np.asarray([r[2] for r in data])
    assert np.isfinite(X).all() and np.isfinite(y).all()
    x=X[~test];v=y[~test]
    # Regularization shrinks sparse interactions to a pooled estimate.
    lam=np.full(X.shape[1],4.);lam[0]=0.
    if logistic:
        def loss(beta):
            z=x@beta
            return (np.logaddexp(0,z)-v*z).sum()+.5*lam@(beta**2), x.T@(expit(z)-v)+lam*beta
        fit=minimize(loss,np.zeros(X.shape[1]),jac=True,method='L-BFGS-B')
        assert fit.success
        w=fit.x
        pred=expit(X@w)
    else:
        w=np.linalg.solve(x.T@x+np.diag(lam),x.T@v)
        pred=X@w
    err=lambda p:float(np.mean((y[test]-p)**2))
    metric=dict(n_train=len(v),n_test=int(test.sum()),mse=err(pred[test]),constant_mse=err(v.mean()))
    for opp in ['g5','holdem','final']:
        k=test&np.array([r[3]==opp for r in data])
        metric[opp]=[int(k.sum()),float(y[k].mean()),float(pred[k].mean())]
    return w.round(10).tolist(),metric

hist=defaultdict(list)
bets=[];checks=[]
sessions=defaultdict(list)
for opp,r in rows():
    sessions[opp,int(r['deal'])//100000000,int(r['block']),int(r['side'])].append(r)
assert len(sessions)==280
for (opp,source,b,side),rr in sorted(sessions.items()):
    history=[]
    test=(b%5==4)
    assert len(rr)==(125 if opp=='g5' else 100)
    for r in sorted(rr,key=lambda r:int(r['deal'])):
        seat=int(r['seat'])
        for a in samples(opp,r):
            if a['st']<2 or a['context']=='reraise':continue
            x=features(history,a['st']+2,a['context'],a['pot'],a['need'],a['e'],seat)
            if a['action']=='r' and .25<=a['size']<.8:
                assert a['reply'] in 'fcr'
                bets.append((x,int(a['reply']=='f'),test,opp))
            elif a['action']=='c' and not a['need']:
                checks.append((x,a['gain'],test,opp))
        history=(history+[observation(seat,list(events(r['line'])))])[-48:]
f,score1=learn(bets,True)
c,score2=learn(checks,False)
save('model',dict(fold=f,check=c))
save('TRAIN',dict(response=score1,check=score2))
