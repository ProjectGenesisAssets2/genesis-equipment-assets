"""Cross-block model disagreement is a regularizer, not a confidence interval."""
import math, json, statistics as st, hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from dolly_ev import predict,scores,choose

def export(reg):
    trees=[]
    for tree, in reg._predictors:
        trees.append([[float(t['value'])] if t['is_leaf'] else
                      [int(t['feature_idx']),float(t['num_threshold']),int(t['left']),int(t['right'])]
                      for t in tree.nodes])
    return [float(reg._baseline_prediction.item()),trees]

def utility(net,cap):
    # Lower partial second moment, normalized to BB. Losing the full
    # contestable stack costs one additional effective stack in training.
    return net - min(0.,net)**2/cap

def fit(data):
    heads={}
    for m in range(5):
        heads[str(m)]=[]
        for group in range(3):
            rows=[(x,(utility(y[m],x[17])-utility(y[x[0]],x[17]))/(math.expm1(x[12])+x[17]-x[14]))
                  for i,j,x,y in data if (i%10000//250)%3==group and m in y and m!=x[0]]
            X,Y=map(np.array,zip(*rows))
            reg=HistGradientBoostingRegressor(max_iter=55,max_leaf_nodes=9,
                learning_rate=.085,min_samples_leaf=80,l2_regularization=2,
                early_stopping=False,random_state=431)
            reg.fit(X,Y)
            head=export(reg)
            assert np.allclose([predict(head,x) for x in X[:300]],reg.predict(X[:300]),atol=1e-10,rtol=0)
            heads[str(m)].append(head)
            print('fit',m,group,len(X),flush=True)
    return dict(heads=heads,states=len(data))

def tune(model, dev):
    # Full observed counterfactual for the FIRST deviation. Continuation is 076.
    cache=defaultdict(list)
    for i,j,x,y in dev:
        cache[i].append((scores(model,x,y),x[0],y,x[17]))
    table=[]
    for lam in (0,.5,1,1.5,2,3,4,6):
        blocks=defaultdict(float)
        changes=0
        for i,seq in cache.items():
            blocks[i//250]+=0
            for vals,base,y,cap in seq:
                move=choose(vals,lam)
                if move!=base:
                    blocks[i//250]+=(utility(y[move],cap)-utility(y[base],cap))*.4
                    changes+=1
                    break
        z=list(blocks.values())
        assert len(z)==54
        mu=st.mean(z)
        se=st.stdev(z)/math.sqrt(len(z))
        table.append(dict(lam=lam,changes=changes,utility100=mu,se=se,criterion=mu-se))
    print('DEV',json.dumps(table),flush=True)
    model['penalty']=max(table,key=lambda r:r['criterion'])['lam']
    Path('ev-development.json').write_text(json.dumps(table,indent=2))

if __name__=='__main__':
    data=[];dev=[];seen=set()
    for shard in range(18):
        records=json.loads(Path(f'train-{shard}.json').read_text())
        for i,j,x,y in records:
            assert (i,j) not in seen and 10**9+10000*shard<=i<10**9+10000*shard+3000
            seen.add((i,j))
            (data if i%10000<2250 else dev).append((i,j,x,{int(k):v for k,v in y.items()}))
    model=fit(data)
    model['objective']='net - min(0,net)^2/effective_stack'
    tune(model,dev)
    raw=json.dumps(model,separators=(',',':'),allow_nan=False).encode()
    Path('ev-model.json').write_bytes(raw)
    print('FROZEN',hashlib.sha256(raw).hexdigest(),len(raw),model['penalty'],model['states'])
