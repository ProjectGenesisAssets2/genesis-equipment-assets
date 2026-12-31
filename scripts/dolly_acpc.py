"""Dolly ACPC. Research only. Preserve 2.1 outside the supervised domain."""
from functools import lru_cache
from pathlib import Path
import base64,gzip,hashlib,json,random
import numpy as np
from acpc_features import features,SIZES
from dolly21 import Robust21

@lru_cache(1)
def model():
    import xgboost as xgb
    folder=Path(__file__).resolve().parents[1]/'research/dolly-acpc'
    parts=[json.loads((folder/f'weights-{i}.json').read_text()) for i in (0,1)]
    assert [p['part'] for p in parts]==[0,1]
    data=gzip.decompress(base64.b64decode(''.join(p['model'] for p in parts),validate=True))
    assert all(hashlib.sha256(data).hexdigest()==p['sha256']=='ecf99c56f44c53102ac9810f11d75f4c29911afd9d923e58fd22a290e7809614' for p in parts)
    m=xgb.Booster()
    m.load_model(bytearray(data))
    m.set_param({'nthread':1})
    assert m.num_features()==40
    return m

def visible_history(bb,events,c):
    paid=[bb,bb//2]
    out=[]
    for p,st,kind,added,pot,inc in events:
        assert sum(paid)==pot
        high=max(paid)
        paid[p]+=added
        assert inc==max(0,paid[p]-high)
        out.append((p,st,kind,inc/(2*high)))
    assert paid==list(c)
    return out

def distribution(raw,targets,minimum,c):
    # Coalesce equal chip amounts. Remove actions closed by the betting rules.
    outcomes={}
    for j,weight in enumerate(raw):
        if j<=1:
            if j not in targets:continue
            key=(j,None)
        elif 3 in targets and minimum is not None:
            high=int(targets[3])
            peak=int(max(c))
            assert peak<minimum<=high
            amt=high if j==7 else min(high,max(int(minimum),round(peak*(1+2*SIZES[j-2]))))
            key=(3 if amt==high else 2,amt)
        else:continue
        outcomes[key]=outcomes.get(key,0.)+float(weight)
    assert outcomes and sum(outcomes.values())>0
    return outcomes

class Academic(Robust21):
    def __init__(self,n,name,snapshot=None):
        super().__init__(n,name,snapshot)
        self.acpc_seed=(snapshot or {}).get('acpc_seed',42786)
        self.sequence=(snapshot or {}).get('acpc_sequence',0)

    def snapshot(self):
        return dict(super().snapshot(),acpc_seed=self.acpc_seed,acpc_sequence=self.sequence)

    def start(self,ids,stacks,bb):
        super().start(ids,stacks,bb)
        self.supervised=self.n==2 and bb%2==0 and all(x==200*bb for x in stacks)
        self.mix=random.Random(f'acpc17/{self.acpc_seed}/{self.sequence}/{self.seat}')
        self.sequence+=1
        self.elicited=[]

    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        if not self.supervised:
            return super().reviewed(h,b,f,c,targets,hist,minimum,public_events)
        assert not f and self.seat is not None and 1 in targets
        self.observe_board(b)
        events=visible_history(self.bb,public_events,c)
        x=features(h,b,self.seat,[v/self.bb for v in c],events)
        raw=model().inplace_predict(np.asarray([x],dtype=np.float32))[0]
        assert len(raw)==8 and np.isfinite(raw).all()
        dist=distribution(raw,targets,minimum,c)
        key=self.mix.choices(list(dist),weights=list(dist.values()),k=1)[0]
        self.elicited.append(key)
        self.risk.append(dict(street=len(b),slot=key[0],target=key[1],reason='acpc_policy'))
        return key
