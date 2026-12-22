from learn043 import Integrated,Base,Session,P,json,os,HoldemState,spec
from learn026 import menu,action_for_slot,np

class RC(Integrated):
    def act(self,s):
        # Match the browser distinction between pot and shove at exactly one pot left.
        p=s.current_player()
        raw=np.asarray(s.raw.information_state_tensor())
        h=list(map(int,np.flatnonzero(raw[2:54])))
        b=list(map(int,np.flatnonzero(raw[54:106])))
        legal=list(menu(s));same=2 in legal and menu(s)[2]==400
        if same: legal[legal.index(2)]=3
        a=self.table.decide(h,b,set(),list(map(int,s._contributions)),legal)
        return action_for_slot(s,2 if same and a==3 else a)

model=json.loads(P('research/dolly2-043/policy.json').read_text())
j=int(os.environ['SHARD'])
out=[]
from session045 import Session as New
from learn045 import play
plan=json.loads(P('research/dolly2-045/policy047.json').read_text())
for t in (40,6):
    for seat in (0,1):
        name=f'paired047-{j}-{seat}-{t}'
        agents=[Session(name,model,44),New(name,model,47,plan)]
        controls=[RC(),RC()]
        for h in range(500):
            i=4600000+500*j+h
            initial=HoldemState.new(1702600000+i,spec)
            row=[i,t,seat]
            for a,b in zip(agents,controls):
                s=initial.clone()
                a.begin()
                if t==40:
                    b.table.begin(1-seat,[400,400],2)
                    while not s.is_terminal():
                        agent=a if s.current_player()==seat else b
                        s.apply_action(agent.act(s))
                    assert sum(s.returns())==0
                    v=s.returns()[seat]/2
                    b.table.finish(-2*v)
                else:v,_=play(s,a,i,t,seat)
                a.finish(v)
                row.append(v)
            if not seat:assert row[3]==row[4]
            row.append(a.defEdit)
            out.append(row)
P('duel.json').write_text(json.dumps(out))
