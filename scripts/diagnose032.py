"""Leave out each rule family on the exact fixed test seeds used for profile 1."""
from learn032 import P,json,np,stats,os,sys,Session,HoldemState,spec,finish
families=['2.free','3.free','3.bet']
def simulate(j):
    table=json.loads(P('research/dolly2-032/policy.json').read_text())
    agents=[Session(f'test032-1-{j}',table={k:v for k,v in table.items() if not k.startswith(f)}) for f in families]
    rows=[]
    for h in range(1000):
        i=700000+4000*j+h
        row=[i]
        for a in agents:
            a.begin()
            v,_=finish(HoldemState.new(1702600000+i,spec),a,i,h%2,1,0)
            a.finish(v)
            row.append(v)
        rows.append(row)
    P('variants.json').write_text(json.dumps(rows))
if sys.argv[1]=='train':simulate(int(os.environ['SHARD']))
else:
    groups=[json.loads(P(f'data/session-{j}/variants.json').read_text()) for j in range(16)]
    assert len(groups)==16 and all(len(g)==1000 for g in groups)
    print(np.array(groups)[:,:,1:].sum((0,1)))
    P('variants.json').write_text(json.dumps(groups))
