"""Fit paired terminal advantages across all seat counts and choose on whole blocks."""
from collections import defaultdict
from pathlib import Path
import json, hashlib, math
from statistics import mean, stdev
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from ev_fit import export
from dolly_ev import predict
from dolly21 import scores,select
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
                    train.append(((block//3+i)%3,family,x,y))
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
                if g!=group or x[0]==m or m not in y or (variant=='plain' and f==0):
                    continue
                units=math.expm1(x[12])+max(0,x[17]-x[14])
                delta=(utility(y[m],risk,x[17])-utility(y[x[0]],risk,x[17]))/units
                rows.append((x,delta))
            X,Y=[np.array(v,dtype=float) for v in zip(*rows)]
            if variant=='blind':
                X[:,34:40]=0
                X[:,48:50]=0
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


def development(heads,risk,dev):
    sequences=[(i,f,[(x[0],scores(heads,x,y),y) for x,y in seq]) for i,f,seq in dev]
    for lam in (0.,.5,1.,1.5,2.,3.):
        groups=defaultdict(float)
        changes=0
        for i,f,seq in sequences:
            groups[f,i]+=0.
            for base,values,y in seq:
                m=select(values,lam)
                if m!=base:
                    changes+=1
                    groups[f,i]+=(y[m]-y[base])/2
                    break
        stats=[]
        for f in range(3):
            blocks=[groups[f,i] for i in range(20)]
            stats.append([mean(blocks),stdev(blocks)/math.sqrt(20)])
        yield {'risk':risk,'lambda':lam,'changes':changes,'domains':stats,
               'criterion':min(mu-se for mu,se in stats)}


def write(name,result):
    raw=json.dumps(result,separators=(',',':'),allow_nan=False).encode()
    Path(name).write_bytes(raw)
    print(name,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)


if __name__=='__main__':
    searches=combine()
    write('d21-search.json',[{k:v for k,v in z.items() if k!='counts'} for z in searches])
    train,dev=load()
    grid=[]
    models={}
    for risk in (0.,.5,1.):
        heads=fit(train,risk,'full')
        models[risk]=heads
        grid.extend(development(heads,risk,dev))
        print('fit',risk,len(train),flush=True)
    winner=max(grid,key=lambda v:v['criterion'])
    print('CALIBRATED',winner,flush=True)
    meta={'train_states':len(train),'train_hands':36000,'development_hands':len(dev),
          'lambda':winner['lambda'],'risk':winner['risk']}
    write('d21-dev.json',dict(meta=meta,grid=grid))
    write('dolly21.json',dict(**meta,heads=models[winner['risk']]))
    for variant in ('blind','plain'):
        write('dolly21-'+variant+'.json',dict(**meta,heads=fit(train,winner['risk'],variant)))
