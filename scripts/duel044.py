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
for control in (40,34):
    for seat in (0,1):
        a=Session(f'duel044-{j}-{seat}',model,44)
        b=RC() if control==40 else Base(f'duel034-{j}-{1-seat}')
        for h in range(500):
            i=2800000+500*j+h
            s=HoldemState.new(1702600000+i,spec)
            a.begin()
            if control==40:b.table.begin(1-seat,[400,400],2)
            else:b.begin()
            while not s.is_terminal():
                agent=a if s.current_player()==seat else b
                s.apply_action(agent.act(s))
            assert sum(s.returns())==0
            v=s.returns()[seat]/2
            a.finish(v)
            if control==40:b.table.finish(-2*v)
            else:b.finish(-v)
            out.append([i,control,seat,v,a.edits])
P('duel.json').write_text(json.dumps(out))
