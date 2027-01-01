"""Counterfactual correction of the first postflop action. Offline experiments only."""
from functools import lru_cache
from pathlib import Path
import base64, gzip, hashlib, json
import numpy as np
from acpc_features import features
from dolly_acpc import Academic, visible_history

ROOT=Path(__file__).resolve().parents[1]/'research/dolly-policy'
MODES=('memory','blind','family','masked')

def row(a,h,b,c,events,key):
    bb=a.bb
    v=features(h,b,a.seat,[t/bb for t in c],visible_history(bb,events,c))
    # Original sampled action is available before all counterfactual branches.
    size=0 if key[1] is None else (key[1]-max(c))/(2*max(c))
    q=a.memo.get(a.ids[1-a.seat],())
    # Laplace smoothing. All entries are from completed hands only.
    x=(*v,key[0],size,len(q),*((1+sum(z[j] for z in q))/(2+len(q)) for j in range(3)))
    assert len(x)==46 and np.isfinite(x).all()
    return [float(z) for z in x]

def options(key,c,targets,minimum):
    out={1:(1,None)}
    if 0 in targets:out[0]=(0,None)
    if minimum is not None and 3 in targets:
        amt=max(minimum,4*max(c)) # high + 1.5 times the pot after calling
        if amt<targets[3]:out[2]=(2,int(amt))
    return {j:k for j,k in out.items() if k!=key}

@lru_cache(4)
def read(mode):
    import xgboost as xgb
    split=mode in ('family','masked')
    folder=ROOT/'family' if split else ROOT
    arm={'family':'memory','masked':'blind'}.get(mode,mode)
    meta=json.loads((folder/(arm+'.json')).read_text())
    assert arm==meta['mode']
    models={}
    for j,pair in meta['models'].items():
        engines=[]
        for head in pair:
            data=gzip.decompress(base64.b64decode(head['data'],validate=True))
            assert hashlib.sha256(data).hexdigest()==head['sha256']
            m=xgb.Booster()
            m.load_model(bytearray(data))
            m.set_param({'nthread':1})
            assert m.num_features()==(46 if arm=='memory' else 42)
            engines.append(m)
        assert len(engines)==(4 if split else 2)
        models[int(j)]=engines
    assert set(models)=={0,1,2}
    return models

def select(x,menu,mode,models):
    data=np.asarray([x if mode in ('memory','family') else x[:42]],dtype=np.float32)
    scores={-1:0.}
    for j in sorted(menu):
        scores[j]=min(float(m.inplace_predict(data)[0]) for m in models[j])
    return max(scores,key=scores.get),scores

class Policy(Academic):
    def __init__(self,n,name,snapshot=None,mode='memory'):
        super().__init__(n,name,snapshot)
        assert mode in (*MODES,'collect','blend')
        self.mode=mode
        self.force=None

    def start(self,*args):
        super().start(*args)
        self.probe=None
        self.edited=False
        self.vote=(-1,-1,-1,'no_flop')

    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        key=super().reviewed(h,b,f,c,targets,hist,minimum,public_events)
        if not self.supervised or not b or self.probe is not None:return key
        x=row(self,h,b,c,public_events,key)
        menu=options(key,c,targets,minimum)
        self.probe=(x,menu,c[self.seat]/self.bb,2*max(c)/self.bb)
        if not menu:
            self.vote=(-1,-1,-1,'consensus')
            return key
        if self.mode=='collect':
            if self.force is None:return key
            choice,scores=self.force,{}
        elif self.mode=='blend':
            from dolly_blend import choose
            choice,scores,self.vote=choose(x,menu)
            if choice==-1:return key
        else:
            choice,scores=select(x,menu,self.mode,read(self.mode))
            if choice==-1:return key
        self.edited=True
        move,target=menu[choice]
        self.risk[-1].update(reason='paired_flop',proposal=key,slot=move,target=target,values=scores)
        return move,target
