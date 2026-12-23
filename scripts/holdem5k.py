from train066 import RangeBot, RC, HoldemState, spec, Path, json, os
from learn026 import adversary
weights=json.loads(Path('research/dolly2-066/policy066.json').read_text())
j=int(os.environ['BATCH'])
rows=[]
for block in range(j*5,j*5+5):
    a=RangeBot(f'holdem5k-{block}',weights)
    for h in range(200):
        i=16100000+block*200+h
        seat=h%2
        s=HoldemState.new(1702600000+i,spec)
        a.begin()
        step=n=0
        while not s.is_terminal():
            if s.current_player()==seat:
                s.apply_action(a.act(s))
                n+=1
            else:
                adversary(s,i,step,3)
                step+=1
        assert sum(s.returns())==0
        v=s.returns()[seat]
        a.finish(v/spec.big_blind)
        rows.append([i,seat,int(100*v/spec.big_blind),n,step,bool(a.review066 and a.review066['fold'])])
assert len(rows)==1000
Path('rows.json').write_text(json.dumps(rows))
