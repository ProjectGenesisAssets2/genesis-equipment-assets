from learn061 import *
from learn043 import game,load_agent,hashlib
path=Path('reference/artifacts/deployment/holdem-ppo.pt').resolve()
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
game.bot=load_agent(str(path))
policy=json.loads(Path('research/dolly2-061/policy061.json').read_text())
assert policy
j=int(os.environ['SHARD'])
rows=[]
unit()
for z,t in enumerate((2,3,4,6,40)):
    name=f'held061-{j}-{t}'
    agents=[New(name,'low'),Player(name,policy)]
    rc=[RC(),RC()] if t==40 else [None,None]
    same=True
    for h in range(800):
        i=8900000+j*4000+z*800+h
        initial=HoldemState.new(1702600000+i,spec)
        seat=h%2
        row=[i,t,seat]
        for a,b in zip(agents,rc):
            a.begin()
            if b:b.table.begin(1-seat,[spec.stack]*2,spec.big_blind)
            v,jams=finish(initial.clone(),a,b,i,t,seat)
            a.finish(v)
            if b:b.table.finish(-v*spec.big_blind)
            row.extend([v,jams])
        row.append(agents[1].change)
        if row[-1]:same=False
        if same:assert row[3]==row[5]
        rows.append(row)
Path('test061.json').write_text(json.dumps(rows))
