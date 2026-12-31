"""Fit paired terminal advantages across all seat counts and choose on whole blocks."""
from collections import defaultdict
from pathlib import Path
import json, hashlib, math
from statistics import mean, stdev
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from ev_fit import export
from dolly_ev import predict
from dolly21 import scores,select,robust
from d21_generate import combine


def load():
    train=[]
    dev=[]
    decks=set()
    manifest={}
    for i in range(20):
        f=Path(f'paired-{i}.json')
        raw=f.read_bytes()
        manifest[f.name]=hashlib.sha256(raw).hexdigest()
        rows=json.loads(raw)
        assert len(rows)==2400
        for h,(deal,family,deck,base,labels) in enumerate(rows):
            assert deal==4100000000+10000*i+h
            assert family==h//200%3 and deck not in decks
            decks.add(deck)
            block=h//200
            seq=[]
            for idx,x,rewards in labels:
                y={int(a):v for a,v in rewards.items()}
                assert len(x)==50 and all(map(math.isfinite,x))
                assert y[x[0]]==base and 1 in y and all(map(math.isfinite,y.values()))
                assert 0 not in y or y[0]==-x[14]
                if block<9:
                    train.append((family,family,x,y))
                else:
                    seq.append((x,y))
            if block>=9:
                dev.append((i,family,seq))
    assert len(decks)==48000 and len(dev)==12000
    Path('d21-sources.json').write_text(json.dumps(manifest,indent=2))
    return train,dev


def utility(y,risk,cap):
    return y-risk*min(0.,y)**2/cap


def fit(data,risk,variant):
    heads={}
    for m in range(5):
        store=[]
        for group in range(3):
            rows=[]
            for g,f,x,y in data:
                if g!=group or x[0]==m or m not in y:
                    continue
                units=math.expm1(x[12])+max(0,x[17]-x[14])
                delta=(utility(y[m],risk,x[17])-utility(y[x[0]],risk,x[17]))/units
                rows.append((x,delta))
            X,Y=[np.array(v,dtype=float) for v in zip(*rows)]
            clf=HistGradientBoostingRegressor(max_iter=64,max_leaf_nodes=10,
                learning_rate=.08,min_samples_leaf=65,l2_regularization=3.,
                early_stopping=False,random_state=2101)
            clf.fit(X,Y)
            head=export(clf)
            assert np.allclose([predict(head,x) for x in X[:300]],
                               clf.predict(X[:300]),rtol=0,atol=1e-10)
            store.append(head)
        heads[str(m)]=store
    return heads



if __name__=='__main__':
    train,dev=load()
    heads=fit(train,0.,'robust')
    changes=0
    gains=np.zeros((3,20))
    for i,f,seq in dev:
        for x,y in seq:
            q=robust(heads,x,y)
            move=select(q,0.)
            if move!=x[0]:
                gains[f,i]+=.5*(y[move]-y[x[0]])
                changes+=1
                break
    summary=dict(train_states=len(train),changes=changes,
                 domains=[[float(g.mean()),float(g.std(ddof=1)/np.sqrt(20))] for g in gains])
    raw=json.dumps({'heads':heads,'lambda':0.,'risk':0.,'criterion':'maximin'},
                   allow_nan=False,separators=(',',':')).encode()
    Path('dolly21-robust.json').write_bytes(raw)
    Path('d21-robust-dev.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    print(summary,hashlib.sha256(raw).hexdigest())