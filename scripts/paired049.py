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
# Fit reference rate only from the two archived 044 sessions.
bands=json.loads(P('research/dolly2-045/bands.json').read_text())
n=bands['opening_c'][0]
hits=bands['response'][0]
p=hits/n
z=1.96
upper=(p+z*z/(2*n)+z*(p*(1-p)/n+z*z/(4*n*n))**.5)/(1+z*z/n)
class Adaptive(New):
    def __init__(self,name):
        super().__init__(name,model,47,plan)
        self.samples=self.raises=0
    def begin(self):
        super().begin()
        self.observed=False
        self.version=44 if self.samples>=20 and self.raises>upper*self.samples else 47
    def act(self,s):
        # After a limp, BB checks or raises. Record once, use next hand only.
        if self.key45 is not None and not self.observed and len(s.history)>=2:
            self.samples+=1
            self.raises+=int(s.history[1]['kind']=='raise_to')
            self.observed=True
        return super().act(s)
print('reference',n,hits,p,upper)
# Fit from 044 records where action starts ck/ (17 bets in 516 opportunities).
nflop=516
pf=17/nflop
limit=(pf+z*z/(2*nflop)+z*(pf*(1-pf)/nflop+z*z/(4*nflop*nflop))**.5)/(1+z*z/nflop)
class Flop(New):
    def __init__(self,name):
        super().__init__(name,model,47,plan)
        self.samples=self.raises=0
    def begin(self):
        super().begin()
        self.observed=False
        self.version=44 if self.samples>=10 and self.raises>limit*self.samples else 47
    def act(self,s):
        if self.key45 is not None and not self.observed and s.street==1 and len(s.history)==3 and s.history[1]['kind']!='raise_to':
            self.samples+=1
            self.raises+=int(s.history[2]['kind']=='raise_to')
            self.observed=True
        return super().act(s)
print('flop',limit)
for t in (5,6,40):
    name=f'paired049-{j}-{t}'
    agents=[New(name,model,44,plan),New(name,model,47,plan),Flop(name)]
    controls=[RC() for _ in agents] if t==40 else [None]*3
    for h in range(400):
        i=4900000+400*j+h
        initial=HoldemState.new(1702600000+i,spec)
        row=[i,t]
        for a,b in zip(agents,controls):
            s=initial.clone()
            a.begin()
            if t==40:
                b.table.begin(0,[400,400],2)
                while not s.is_terminal():
                    agent=a if s.current_player()==1 else b
                    s.apply_action(agent.act(s))
                assert sum(s.returns())==0
                v=s.returns()[1]/2
                b.table.finish(-2*v)
            else:v,_=play(s,a,i,t,1)
            a.finish(v)
            row.append(v)
        row.extend([agents[1].defEdit,a.defEdit,a.samples,a.raises,a.version])
        assert 0<=a.raises<=a.samples<=h+1
        out.append(row)
P('paired049.json').write_text(json.dumps(out))
