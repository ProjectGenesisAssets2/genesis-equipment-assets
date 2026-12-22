from learn053 import *
from learn052 import Candidate as Flop,choices as flop_choices
flop_rules=json.loads(P('research/dolly2-052/policy052.json').read_text())
class Combined(Candidate):
    def act(self,s):
        m=super().act(s)
        k,opts=flop_choices(s,m)
        return opts.get(flop_rules.get(k),m)
from learn043 import game,load_agent,hashlib
path=P('reference/artifacts/deployment/holdem-ppo.pt').resolve()
assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
game.bot=load_agent(str(path))
rules=json.loads(P('research/dolly2-053/policy053.json').read_text())
j=int(os.environ['SHARD'])
out=[]
for t in (2,3,4,6):
 for seat in (0,1):
    name=f'test053-{j}-{seat}-{t}'
    a=Session(name,model,47,plan)
    b=Candidate(name,rules)
    c=Flop(name,flop_rules)
    d=Combined(name,rules)
    identical=True
    for h in range(500):
        i=5500000+500*j+h
        initial=HoldemState.new(1702600000+i,spec)
        row=[i,t,seat]
        for agent in (a,b,c,d):
            agent.begin()
            v,_=play(initial.clone(),agent,i,t,seat)
            agent.finish(v)
            row.append(v)
        if b.edit:identical=False
        if identical:assert row[3]==row[4]
        out.append(row+[b.edit,c.edit,d.edit])
P('test053.json').write_text(json.dumps(out))
