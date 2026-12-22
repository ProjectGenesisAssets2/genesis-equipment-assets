"""One intervention on first river decision. Preserve all later policy layers."""
from learn045 import P,json,os,HoldemState,spec,Session,model,rival,play,Action,strength,menu,action_for_slot
import bisect,copy
plan=json.loads(P('research/dolly2-045/policy047.json').read_text())

def choices(s,m):
    if s.street!=3:return None,{}
    p=s.current_player()
    if any(e['street']==3 and e['player']==p for e in s.history):return None,{}
    c=s._contributions
    cost=max(c)-c[p]
    pot=sum(c)+cost
    if pot>20*s.spec.big_blind or cost>6*s.spec.big_blind:return None,{}
    opts={'pass':Action('call')}
    if cost:opts['fold']=Action('fold')
    _,_,lo,hi=s._legal()
    if lo is not None:
        for name,num in [('half',1),('pot',2)]:
            to=max(c)+pot*num//2
            if lo<=to<hi:opts[name]=Action('raise_to',to-s._street_start[p])
    q=strength(s,512)
    base='jam' if m.kind=='raise_to' and 3 in menu(s) and m==action_for_slot(s,3) else m.kind
    key=f"{p}.{int(cost>0)}.{base}.{bisect.bisect_right([.3,.5,.68,.8,.9],q)}"
    return key,{k:v for k,v in opts.items() if v!=m}

class Candidate(Session):
    def __init__(self,name,rules):
        super().__init__(name,model,47,plan)
        self.rules=rules
    def begin(self):
        super().begin()
        self.edit=None
    def act(self,s):
        m=super().act(s)
        key,opts=choices(s,m)
        name=self.rules.get(key)
        if name not in opts:return m
        self.edit=key
        return opts[name]

def train(j):
    rows=[]
    for t in (0,1,5):
        a=Session(f'train053-{j}-{t}',model,47,plan)
        for h in range(1000):
            i=5400000+j*3000+(0,1,5).index(t)*1000+h
            seat=h%2
            s=HoldemState.new(1702600000+i,spec)
            a.begin()
            step=0
            row=None
            while not s.is_terminal():
                if s.current_player()!=seat:
                    rival(s,i,step,t)
                    step+=1
                    continue
                m=a.act(s)
                if s.street==3 and row is None:
                    key,opts=choices(s,m)
                    alts={}
                    for name,move in opts.items():
                        alt=s.clone()
                        alt.apply_action(move)
                        reply=None
                        if not alt.is_terminal() and alt.current_player()!=seat:
                            rival(alt,i,step,t)
                            reply=alt.history[-1]['kind']
                        v,_=play(alt,copy.deepcopy(a),i,t,seat,step+int(reply is not None))
                        alts[name]=[v,reply]
                    row=[i,t,key,alts]
                s.apply_action(m)
            v=s.returns()[seat]/2
            a.finish(v)
            if row and row[3]:rows.append(row+[v])
    return rows

if __name__=='__main__':
    P('train053.json').write_text(json.dumps(train(int(os.environ['SHARD']))))
