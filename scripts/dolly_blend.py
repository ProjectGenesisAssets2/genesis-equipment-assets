"""A single public-information gate over three frozen flop proposals."""
from functools import lru_cache
from pathlib import Path
import hashlib, json, gzip, base64
import numpy as np
from dolly_policy import read

ROOT=Path(__file__).resolve().parents[1]/'research/dolly-blend'
ADVISERS=('memory','family')

def advice(rows,slots):
    # Map each distinct legal alternative to the six predicted gains.
    data=np.asarray(rows,dtype=np.float32)
    return {k:np.stack([m.inplace_predict(data) for name in ADVISERS
                        for m in read(name)[k]],axis=1) for k in sorted(slots)}

def gate_rows(x,slots,values,i=0):
    # Exactly the original conservative rules, including ties in favour of ACPC.
    scores=[{-1:0.},{-1:0.}]
    for k in sorted(slots):
        z=values[k][i]
        scores[0][k]=float(min(z[:2]))
        scores[1][k]=float(min(z[2:]))
    a,b=[max(s,key=s.get) for s in scores]
    rows={}
    for k in sorted({a,b}-{-1}):
        z=values[k][i].tolist()
        assert len(z)==6
        # Context, equity, original proposal, prior observations, endorsements,
        # raw value predictions and score gaps. No opponent IDs or latent cards.
        row=[x[t] for t in (1,2,4,5,6,7,9,11,13,15,22,23,40,41,42,43,44,45)]
        row.extend([k,int(a==k),int(b==k),*z,
                    scores[0][a]-scores[0][k],scores[1][b]-scores[1][k]])
        assert len(row)==29 and np.isfinite(row).all()
        rows[k]=row
    return a,b,rows

@lru_cache(1)
def gate():
    import xgboost as xgb
    meta=json.loads((ROOT/'gate.json').read_text())
    data=gzip.decompress(base64.b64decode(meta['model'],validate=True))
    assert hashlib.sha256(data).hexdigest()==meta['sha256']
    m=xgb.Booster()
    m.load_model(bytearray(data))
    m.set_param({'nthread':1})
    assert m.num_features()==29
    return m

def choose(x,menu):
    a,b,rows=gate_rows(x,menu,advice([x],menu))
    scores={-1:0.}
    if rows:
        q=gate().inplace_predict(np.array(list(rows.values()),dtype=np.float32))
        assert np.isfinite(q).all()
        scores.update(zip(rows,map(float,q),strict=True))
    k=max(scores,key=scores.get)
    assert k in (-1,a,b)
    source=('consensus' if a==b==-1 else 'acpc' if k==-1 else
            'both' if k==a==b else 'memory' if k==a else 'family')
    return k,scores,(a,b,k,source)
