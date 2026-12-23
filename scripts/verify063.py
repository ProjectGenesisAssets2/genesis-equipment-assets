from train063 import *
from learn043 import game,load_agent,hashlib
path=Path('reference/artifacts/deployment/holdem-ppo.pt').resolve()
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
game.bot=load_agent(str(path))
policy=json.loads(Path('research/dolly2-063/policy063.json').read_text())
assert policy
j=int(os.environ['SHARD'])
rows=[]
for z,t in enumerate((13,14,3,6,40)):
    name=f'verify063-{j}-{t}'
    agents=[Selective(name,table062),Respond(name,policy)]
    rc=[RC(),RC()] if t==40 else [None,None]
    same=True
    for h in range(1200):
        i=10300000+j*6000+z*1200+h
        initial=HoldemState.new(1702600000+i,spec)
        seat=0 if t in (13,14) else h%2
        row=[i,t,seat]
        for a,b in zip(agents,rc):
            a.begin()
            if b:b.table.begin(1-seat,[spec.stack]*2,spec.big_blind)
            if t in (13,14):v=game062(initial.clone(),a,i,t-10)
            else:v=finish(initial.clone(),a,b,i,t,seat)[0]
            a.finish(v)
            if b:b.table.finish(-v*spec.big_blind)
            row.append(v)
        row.append(agents[1].edit063)
        if row[-1] is not None:same=False
        if same:assert row[3]==row[4]
        rows.append(row)
Path('verify063.json').write_text(json.dumps(rows))
