from train068 import *
weights=json.loads(Path('research/dolly2-068/policy068.json').read_text())['weights']
j=int(os.environ['SHARD'])
rows=[]
for z,t in enumerate((2,3,6,13,14,15)):
    name=f'valid068-{j}-{t}'
    a=Defense068(name)
    b=Defense068(name,weights)
    same=True
    for h in range(z,5000,6):
        i=18000000+j*5000+h
        s=HoldemState.new(1702600000+i,spec)
        seat=(h//6+j)%2
        v,original=play066(a,s.clone(),i,t,seat,True)
        u,obs=play066(b,s.clone(),i,t,seat,True)
        fold=None
        if original:
            _,_,d,r=original
            if d['first'] and d['street']==3 and d['cost']>=6 and d['proposed']=='call' and not d['fold']:
                fold=-d['paid']-r
        info=None
        if obs:
            _,_,d,r=obs
            delta=d.get('change',0)
            if delta:
                same=False
                assert u==(-d['paid'] if delta==1 else r)
            info=[d['street'],d['cost'],d['q'],d['p'],d['p68'],.5 if r==0 else float(r>0),delta,delta*(-d['paid']-r)]
        if same:assert v==u
        rows.append([i,t,v,u,fold,info])
assert len(rows)==5000
Path('valid068.json').write_text(json.dumps(rows))
