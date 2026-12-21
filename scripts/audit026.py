import pathlib,json,numpy as np
p=pathlib.Path
read=lambda f:json.loads(p(f).read_text())
model=read('model026/policy.json')
d=read('result026/summary.json')
rows=read('result026/all.json')
assert len(rows)==40000
for style in (3,4):
    r=[x for x in rows if x[2]==style]
    assert [(i,j) for i,j,*_ in r]==[(50000+i,j) for i in range(10000) for j in (0,1)]
    v=np.array([x[4:] for x in r])
    assert np.all(np.abs(v)<=200)
    assert all(x[4]==x[5] or model.get(x[3],0)>0 for x in r)
    z=np.diff(v,axis=1).reshape(-1,2).mean(1)*100
    s=d[str(style)]
    assert np.allclose(s['bb100_delta_ci'],z.mean()+np.array([0,-1,1])*1.96*z.std(ddof=1)/100)
    assert v.sum(0).tolist()==s['net'] and (v==-200).sum(0).tolist()==s['busts']
    print(style,s,'by bucket')
    for k in model:
        h=np.array([x[4:] for x in r if x[3]==k])
        print(k,len(h),h.sum(0))
