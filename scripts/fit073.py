import numpy as np,collections,json
from pathlib import Path
groups=collections.defaultdict(list)
seen=set()
for j in range(45):
    for i,n,k,x,v,alt in json.loads(Path(f'train073-{j}/train073.json').read_text()):
        assert 60000000+j*4000<=i<60000000+(j+1)*4000 and i not in seen and n==2+j%9
        seen.add(i)
        for a,u in alt.items():
            groups[k+'.'+a].append([i//250,x,u-v,max(-20,min(20,u))-max(-20,min(20,v))])
def fit(X,Y):
    mu=X.mean(0);sd=X.std(0)
    mu[0]=0;sd[sd<1e-6]=1
    z=np.clip((X-mu)/sd,-4,4)
    reg=np.eye(z.shape[1])*max(60,len(z)*.06)
    reg[0,0]=1
    w=np.linalg.solve(z.T@z+reg,z.T@Y)
    return mu,sd,w
policy={}
summary={}
for k,rows in sorted(groups.items()):
    if len(rows)<300:continue
    block=np.array([r[0] for r in rows])
    X=np.array([r[1] for r in rows])
    Y=np.array([r[2:] for r in rows])
    pred=np.zeros_like(Y,dtype=float)
    for part in range(5):
        test=block%5==part
        mu,sd,w=fit(X[~test],Y[~test])
        pred[test]=np.clip((X[test]-mu)/sd,-4,4)@w
    ok=(pred[:,0]>0)&(pred[:,1]>.25)
    y=Y[ok,0]
    if len(y)<80:continue
    m=y.mean()
    b=block[ok]
    se=np.linalg.norm(np.bincount(b-b.min(),weights=y-m))/len(y)
    mc=Y[ok,1].mean()
    summary[k]=[len(rows),len(y),m,se,mc]
    if m-2.6*se<=0 or mc<=0:continue
    mu,sd,w=fit(X,Y)
    policy[k]=dict(mu=mu.tolist(),sd=sd.tolist(),w=w.T.tolist(),threshold=.25)
print('FIT073'+json.dumps(dict(hands=180000,eligible=len(seen),alternatives=sum(map(len,groups.values())),checks=summary)))
for k,v in policy.items():print('RULE073'+json.dumps([k,v]))
