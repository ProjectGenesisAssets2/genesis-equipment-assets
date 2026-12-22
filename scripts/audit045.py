import json, pathlib,numpy as np
P=pathlib.Path
def read(k):return json.loads(P(k+'.json').read_text())
plan=read('model045/policy')
train=read('model045/training')
rules={'open':{},'defend':{}}
scores={}
for k,(n,m,e) in train['groups'].items():
    if '/' in k:
        if n>=60 and m>1.96*e:rules['defend'][k]=n
    else:
        bucket,a=k.split('_')
        if n>=150 and m-2*e>scores.get(bucket,0):
            scores[bucket]=m-2*e;rules['open'][bucket]=a
assert plan==rules
print(train['eligible'],rules)
a=np.array(read('result045/all'))
report=read('result045/summary')
assert a.shape==(16,3500,9) and np.isfinite(a).all()
assert np.array_equal(a[:,:,0].ravel(),np.arange(4300000,4356000))
assert np.array_equal(a[:,:,1],np.tile(np.repeat(np.arange(7),500),(16,1)))
assert np.array_equal(a[:,:,2],a[:,:,0]%2)
assert abs(a[:,:,3:6]).max()<=200 and np.isin(a[:,:,6:],[0,1]).all()
assert not a[:,::2,6:].any()
audit={}
for t in range(8):
    z=a if t==7 else a[:,500*t:500*t+500]
    v=z[:,:,3:6];ed=z[:,:,6:]
    r=report[str(t)]
    if t<7:
        for x,y,col in [(1,0,0),(2,1,2)]:
            no_changes=np.cumsum(ed[:,:,col],1)==0
            assert np.array_equal(v[:,:,x][no_changes],v[:,:,y][no_changes])
    assert np.array_equal(v.sum((0,1)),r['net']) and np.array_equal(ed.sum((0,1)),r['edits'])
    assert np.array_equal(v[:,1::2].sum((0,1)),r['sb'])
    assert np.array_equal((v==-200).sum((0,1)),r['busts'])
    audit[t]={}
    for x,y in [(1,0),(2,0),(2,1)]:
        k=f'{x}-{y}'
        d=v[:,:,x]-v[:,:,y]
        blocks=d.mean(1)*100
        m=blocks.mean();e=2.131449546*blocks.std(ddof=1)/4
        assert np.allclose([m,m-e,m+e],r['delta'][k])
        audit[t][k]=dict(ahead=int(sum(blocks>0)),behind=int(sum(blocks<0)),delta=d.sum(),small=d[:,1::2].sum(),big=d[:,::2].sum(),median=float(np.median(blocks)),without_best=d.sum()-d.sum(1).max())
    print(t,r['net'],r['edits'],r['sb'],np.round(list(r['delta'].values()),2).tolist())
print(audit[7])
P('audit045.json').write_text(json.dumps(audit,indent=2))
