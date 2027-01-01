"""Train only on new matched continuations. Never open evaluation results."""
from pathlib import Path
from collections import Counter
from dolly_blend import advice,gate_rows,ADVISERS
from dolly_policy import read,select
import json,gzip,hashlib,base64
import numpy as np
import xgboost as xgb

seen=set()
counts=Counter()
fit=[]
targets=[]
files={}
for part in range(16):
    path=Path(f'paired-{part}.json')
    files[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    batch=json.loads(path.read_text())
    assert len(batch)==6000
    states=[]
    for j,(deal,deck,family,x,base,labels) in enumerate(batch):
        assert deal==10100000000+part*10000+j and deck not in seen
        seen.add(deck)
        assert family==j//250%4 and abs(base)<=200
        counts[f'env_{family}']+=1
        if x:
            assert len(x)==46 and x[0]==3 and 0<=x[42]<=min(j%250,48)
            counts['flops']+=1
        if not labels:continue
        assert x
        for k,(alt,y) in labels.items():
            assert abs(alt)<=200 and abs(y*2*x[9]-(alt-base))<1e-6
            if k=='0':assert alt==-x[10]
        counts['alternatives']+=len(labels)
        states.append((x,{int(k):v[1] for k,v in labels.items()}))
    values=advice([x for x,_ in states],range(3))
    for i,(x,options) in enumerate(states):
        a,b,rows=gate_rows(x,options,values,i)
        if i%50==0:
            for name,act in zip(ADVISERS,(a,b)):
                assert act==select(x,options,name,read(name))[0]
            counts['matched_frozen']+=1
        counts['disagreements']+=bool(rows)
        for k,row in rows.items():
            counts['both' if a==b else 'memory' if a==k else 'family']+=1
            fit.append(row)
            targets.append(options[k])
assert len(seen)==96000 and all(counts[f'env_{k}']==24000 for k in range(4))
assert all(counts[k]>0 for k in ('both','family','memory'))
params=dict(objective='reg:squarederror',tree_method='hist',nthread=1,eta=.075,
            max_depth=3,min_child_weight=150,reg_lambda=40,seed=7143)
train=xgb.DMatrix(np.array(fit,dtype=np.float32),label=targets,nthread=1)
model=xgb.train(params,train,num_boost_round=64)
data=bytes(model.save_raw(raw_format='ubj'))
meta=dict(hands=len(seen),counts=counts,examples=len(fit),files=files,params=params,
          rounds=64,sha256=hashlib.sha256(data).hexdigest())
print(meta)
Path('fit.json').write_text(json.dumps(meta,indent=2,sort_keys=True))
Path('gate.json').write_text(json.dumps(dict(sha256=meta['sha256'],
    model=base64.b64encode(gzip.compress(data,mtime=0)).decode())))
Path('training-decks.txt').write_text('\n'.join(sorted(seen)))
