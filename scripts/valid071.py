from train071 import *
params=json.loads(Path('research/dolly2-071/policy071.json').read_text())['params']
j=int(os.environ['SHARD'])
profiles=(2,3,6,13,14,15)
rows=[]
for z in range(9):
    length=200 if 2<=z<7 else 1000
    fixed=profiles[(2*j+z)%6] if z<2 else profiles[(j*5+z-2)%6]
    kind='switch' if z==7 else 'rc' if z==8 else str(length)
    name=f'test071-{j}-{z}'
    agents=[agent071(name,p) for p in ('066','070',params)]
    if params[4]:agents.append(Plan070(name,post))
    controls=[RC() if z==8 else None for _ in agents]
    assert len(agents[2].public071)==0
    for h in range(length):
        i=42000000+j*5000+len(rows)
        t=(40 if z==8 else ((2,13,3,15,6) if j%2==0 else (14,2,6,3,13))[h//200] if z==7 else fixed)
        seat=(j+h+z)%2
        initial=HoldemState.new(1702600000+i,spec)
        vals=[play071(a,initial,i,t,seat,b) for a,b in zip(agents,controls)]
        if not params[4]:vals.append(vals[0])
        if (h+int((j+z)%2==0))//2<params[1]:assert not vals[2][1]
        if not vals[2][1] and vals[2][2]:assert not vals[2][2][0].startswith('0.')
        rows.append([i,t,kind,h,seat,[x[0] for x in vals],int(vals[2][1]),int(bool(vals[2][2] and vals[2][2][0].startswith('0.'))),int(vals[2][3])])
assert len(rows)==5000
Path('valid071.json').write_text(json.dumps(rows))
