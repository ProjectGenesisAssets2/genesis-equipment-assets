from train065 import *
table=json.loads(Path("research/dolly2-065/policy065.json").read_text())
from learn043 import game,load_agent,hashlib
path=Path('reference/artifacts/deployment/holdem-ppo.pt').resolve()
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
game.bot=load_agent(str(path))
policy=json.loads(Path('research/dolly2-064/policy064.json').read_text())
assert policy
j=int(os.environ['SHARD'])
rows=[]
for z,t in enumerate((13,14,3,6,40)):
    name=f'verify065-{j}-{t}'
    agents=[Respond(name,policy),Guard(name,table)]
    rc=[RC(),RC()] if t==40 else [None,None]
    same=True
    for h in range(1200):
        i=13000000+j*6000+z*1200+h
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
        row.append(agents[1].edit065)
        if row[-1] is not None:same=False
        if same:assert row[3]==row[4]
        rows.append(row)
Path('verify065.json').write_text(json.dumps(rows))

if j<10:
    from poker_lab.slumbot import state_from_response
    from learn026 import encode_action
    old=json.loads(Path('prior/hands.json').read_text())
    assert old['batch']==j and len(old['hands'])==200
    a=Respond(f'slumbot064-live-{j}',policy)
    shadow=[]
    audit=[]
    for h in old['hands']:
        a.begin()
        seen=False
        for d in h['decisions']:
            s=state_from_response(d['view'])
            m=a.act(s)
            c=context(s)
            assert encode_action(m,facing_bet=c.cost>0)==d['sent']
            if abs(h['winnings_chips'])==20000:
                audit.append([j,h['hand'],h['winnings_chips'],d['view']['hole_cards'],s.street,d['sent'],strength(s,512),c.cost/c.pot,c.cost,c.paid[c.hero]])
            if seen:continue
            k,opts=choices(s,m)
            if not opts:continue
            seen=True
            act=table.get(k)
            if act in opts:
                v=h['winnings_chips']
                delta=-c.paid[c.hero]-v if act=='fold' else None
                shadow.append([j,h['hand'],k,act,v,delta,c.cost,c.paid[c.hero]])
        a.finish(h['winnings_chips']/100)
    Path('shadow065.json').write_text(json.dumps(shadow))
    Path('audit065.json').write_text(json.dumps(audit))
