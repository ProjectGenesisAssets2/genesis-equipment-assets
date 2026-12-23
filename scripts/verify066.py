from train066 import *
model=json.loads(Path('research/dolly2-066/policy066.json').read_text())
j=int(os.environ['SHARD'])
rows=[]
for z,t in enumerate((2,3,6,13,14,15)):
    name=f'hold066-{j}-{t}'
    a=RangeBot(name,None)
    b=RangeBot(name,model)
    same=True
    for h in range(1000):
        i=15000000+j*6000+z*1000+h
        s=HoldemState.new(1702600000+i,spec)
        base,_=play066(a,s.clone(),i,t,h%2)
        cand,obs=play066(b,s.clone(),i,t,h%2,True)
        details=None
        if obs:
            _,_,d,v=obs
            assert d['p'] is not None
            if d['fold']:
                assert cand==-d['paid']
                same=False
            elif d['proposed']=='call':assert cand==v
            details=[d['q'],d['p'],d['price'],v,d['fold'],d['cost'],d['proposed']]
        if same:assert base==cand
        rows.append([i,t,base,cand,details])
Path('verify066.json').write_text(json.dumps(rows))
