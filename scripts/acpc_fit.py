"""One multiclass distribution across streets. Hyperparameters fixed before scoring."""
import json,hashlib,csv,time,collections,math,base64,gzip
from pathlib import Path
import xgboost as xgb
import numpy as np
from scipy.stats import t

folder=Path('research/dolly-acpc')
files=list(csv.DictReader(open('series.csv')))
assert len(files)==203 and sum(int(x['hands']) for x in files)==609000
assert set(x['file'] for x in files)==set(json.loads((folder/'sha.json').read_text()))
fit=[r for r in files if r['split']=='fit']
test=[r for r in files if r['split']=='test']
a={r['group'] for r in fit}
b={r['group'] for r in test}
assert len(fit)==158 and len(test)==45 and len(a)==67 and len(b)==20 and a.isdisjoint(b)
def load(row):
    mat=np.loadtxt('data/'+row['file'][:-5]+'.csv.gz',delimiter=',',dtype=np.float32)
    assert mat.shape==(int(row['decisions']),41) and np.isfinite(mat).all()
    return mat
def counts(rows):
    return dict(hands=sum(int(r['hands']) for r in rows),series=len(rows),
                groups=len({r['group'] for r in rows}),decisions=sum(int(r['decisions']) for r in rows))
print('train',counts(fit),'test',counts(test),flush=True)
t0=time.monotonic()
xy=np.vstack(list(map(load,fit)))
x,y=xy[:,:-1],xy[:,-1].astype(int)
assert set(y)==set(range(8))
def keys(x):
    return (4*x[:,0]+2*x[:,1]+x[:,7]).astype(int)
k=keys(x)
prior=np.ones((24,8))
np.add.at(prior,(k,y),1)
prior/=prior.sum(axis=1,keepdims=True)
clf=xgb.train(dict(objective='multi:softprob',num_class=8,eta=.14,max_depth=6,
             min_child_weight=10,tree_method='hist',max_bin=128,nthread=3,seed=54421),
             xgb.DMatrix(x,label=y,nthread=3),num_boost_round=92)
clf.save_model('policy.json')
buf=Path('policy.json').read_bytes()
sha=hashlib.sha256(buf).hexdigest()
print('model',sha,len(buf),'time',time.monotonic()-t0,flush=True)
# A compressed JSON envelope keeps the learned trees in the research branch.
Path('acpc-policy.json').write_text(json.dumps(dict(sha256=sha,encoding='base64-gzip',
    model=base64.b64encode(gzip.compress(buf,mtime=0)).decode()),separators=(',',':'))+'\n')
loaded=xgb.Booster()
loaded.load_model('policy.json')
loaded.set_param({'nthread':1})
def metrics(rows):
    z=np.array(rows)
    n=len(z)
    d=z[:,0]-z[:,1]
    err=float(t.ppf(.975,n-1)*d.std(ddof=1)/math.sqrt(n))
    return dict(n_groups=n,model_logloss=float(z[:,0].mean()),prior_logloss=float(z[:,1].mean()),
                model_accuracy=float(z[:,2].mean()),prior_accuracy=float(z[:,3].mean()),
                delta=float(d.mean()),lo=float(d.mean()-err),hi=float(d.mean()+err))
out=collections.defaultdict(list)
rows=[]
for g in sorted(b):
    data=np.vstack([load(r) for r in test if r['group']==g])
    X,Y=data[:,:-1],data[:,-1].astype(int)
    pred=loaded.inplace_predict(X)
    assert np.isfinite(pred).all() and np.allclose(pred.sum(1),1)
    ref=prior[keys(X)]
    for name,mask in [('all',np.ones(len(Y),bool)),('opening',(X[:,0]==0)&(X[:,1]==1)&(X[:,2]==0)),
       ('vs3bb',(X[:,0]==0)&(X[:,1]==1)&(X[:,2]==2)&(X[:,9]==3)&(X[:,15]==1))]+[(str(i),X[:,0]==i) for i in (0,3,4,5)]:
        if not mask.any():continue
        def score(p):
            return float(-np.log(np.maximum(1e-12,p[mask,Y[mask]])).mean())
        stats=[score(pred),score(ref),float(np.mean(pred[mask].argmax(1)==Y[mask])),
                       float(np.mean(ref[mask].argmax(1)==Y[mask]))]
        out[name].append(stats)
        rows.append([g,name,int(mask.sum()),*stats,*np.bincount(Y[mask],minlength=8).tolist(),
                     *pred[mask].astype(float).sum(0).tolist()])
result=dict(model_sha256=sha,train=counts(fit),test=counts(test),reserved_by_series=True,
            labels=['fold','check_call','1/3','1/2','3/4','pot','1.5pot','all_in'],
            test_metrics={name:metrics(v) for name,v in out.items()})
Path('imitation.json').write_text(json.dumps(result,indent=2)+'\n')
with open('imitation.csv','w') as f:
    writer=csv.writer(f)
    writer.writerow(['group','scope','n','logloss','prior_loss','accuracy','prior_accuracy']+
                    ['observed_'+str(i) for i in range(8)]+['expected_'+str(i) for i in range(8)])
    writer.writerows(rows)
print(result,flush=True)
