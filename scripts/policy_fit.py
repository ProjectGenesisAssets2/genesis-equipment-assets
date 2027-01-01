"""Fit on disjoint session halves or opponent families. No evaluation data are read."""
from pathlib import Path
import json,hashlib,gzip,base64
import numpy as np
import xgboost as xgb
from collections import Counter

import os
family_split=os.getenv('FAMILY_SPLIT')=='1'
groups=4 if family_split else 2
rows=[]
decks=set()
sizes=Counter()
files={}
for part in range(16):
    src=Path(f'paired-{part}.json')
    files[src.name]=hashlib.sha256(src.read_bytes()).hexdigest()
    batch=json.loads(src.read_text())
    assert len(batch)==4000
    for j,(i,deck,family,x,bb,labels) in enumerate(batch):
        assert i==8100000000+part*10000+j and deck not in decks and abs(bb)<=200
        decks.add(deck)
        sizes['hands']+=1
        sizes['probes']+=bool(x)
        sizes['options']+=len(labels)
        sizes['rollouts']+=sum(k!='0' for k in labels)
        for k,(alt,y) in labels.items():
            assert len(x)==46 and abs(alt)<=200 and abs((alt-bb)/(2*x[9])-y)<1e-6
            rows.append((family if family_split else part%2,int(k),x,y))

info=dict(sizes=sizes,files=files,targets={})
if family_split:
    frozen=json.loads(Path('research/dolly-policy/fit.json').read_text())
    assert frozen['files']==files and frozen['sizes']==sizes
    info['groups']=['stable','changing','random','acpc']
for mode,d in [('memory',46),('blind',42)]:
    models={}
    for j in range(3):
        models[j]=[]
        for half in range(groups):
            a=[(x[:d],y) for k,t,x,y in rows if k==half and t==j]
            assert len(a)>300
            info['targets'][f'{j}/{half}']=len(a)
            x,y=zip(*a)
            train=xgb.DMatrix(np.asarray(x,dtype=np.float32),label=np.asarray(y),nthread=1)
            model=xgb.train(dict(max_depth=3,eta=.09,tree_method='hist',min_child_weight=60,
                reg_lambda=25,seed=1701,nthread=1,objective='reg:squarederror'),train,num_boost_round=48)
            data=bytes(model.save_raw(raw_format='ubj'))
            models[j].append(dict(sha256=hashlib.sha256(data).hexdigest(),
                data=base64.b64encode(gzip.compress(data,mtime=0)).decode()))
    Path(mode+'.json').write_text(json.dumps(dict(mode=mode,models=models),separators=(',',':')))
print(info)
Path('fit.json').write_text(json.dumps(info,indent=2,sort_keys=True))
