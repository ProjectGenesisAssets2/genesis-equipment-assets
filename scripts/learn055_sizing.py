"""Dolly 055: learn public-state sizing through paired counterfactual rollouts.
Academic, non-redeemable chips. Frozen 054 is the baseline; no live opponent
or production integration. Heads-up first; no multiplayer claim.
"""
import bisect, collections, copy, json, math, os, statistics, sys
from pathlib import Path
from test054 import Defense
from learn054 import HoldemState, spec, Action, strength
from learn045 import rival, play

FRACTIONS = {'third':(1,3),'half':(1,2),'two_thirds':(2,3),
             'pot':(1,1),'overbet':(3,2)}
OPEN = {'open2':(2,1),'open25':(5,2),'open3':(3,1),'open4':(4,1)}
RERAISE = {'raise2':(2,1),'raise25':(5,2),'raise3':(3,1)}

def choices(s, move):
    if move.kind != 'raise_to':
        return None, {}
    p=s.current_player()
    c=s._contributions
    cost=max(c)-c[p]
    pot=sum(c)+cost
    fold,call,lo,hi=s._legal()
    if lo is None or pot<=0:
        return None, {}
    offset=s._street_start[p]
    opts={}
    def add(name,to):
        if lo<=to<=hi:
            a=Action('raise_to',to-offset)
            if a!=move and a not in opts.values():
                opts[name]=a
    if s.street==0:
        opened=any(e['street']==0 and e['kind']=='raise_to' for e in s.history)
        factors=RERAISE if opened else OPEN
        basis=max(c) if opened else s.spec.big_blind
        for name,(n,d) in factors.items():
            add(name,basis*n//d)
    else:
        for name,(n,d) in FRACTIONS.items():
            add(name,max(c)+pot*n//d)
    add('jam',hi)
    if call:opts['pass']=Action('call')
    if fold:opts['fold']=Action('fold')
    q=strength(s,512)
    eq=bisect.bisect_right([.45,.70,.90],q)
    spr=int((hi-max(c))>4*pot)
    jam=int(move==Action('raise_to',hi-offset))
    key=f'{s.street}.{int(cost>0)}.{eq}.{spr}.{jam}'
    return key,opts

class Sizing(Defense):
    def __init__(self,name,rules):
        super().__init__(name)
        self.rules=rules
    def begin(self):
        super().begin()
        self.sized=set()
        self.edits=0
    def act(self,s):
        m=super().act(s)
        if m.kind!='raise_to' or s.street in self.sized:
            return m
        self.sized.add(s.street)
        key,opts=choices(s,m)
        a=opts.get(self.rules.get(key))
        if a is None:return m
        self.edits+=1
        return a

def train(j):
    rows=[]
    for t in (0,1,5):
        a=Defense(f'train055-{j}-{t}')
        for h in range(800):
            i=6200000+j*2400+(0,1,5).index(t)*800+h
            seat=(h//4)%2
            target=h%4
            s=HoldemState.new(1702600000+i,spec)
            a.begin()
            step=0
            row=None
            while not s.is_terminal():
                if s.current_player()!=seat:
                    rival(s,i,step,t);step+=1
                    continue
                m=a.act(s)
                if row is None and s.street==target:
                    key,opts=choices(s,m)
                    if opts:
                        values={}
                        for name,move in opts.items():
                            b=s.clone()
                            b.apply_action(move)
                            values[name]=play(b,copy.deepcopy(a),i,t,seat,step)[0]
                        row=[i,t,key,values]
                s.apply_action(m)
            v=s.returns()[seat]/2
            assert sum(s.returns())==0
            a.finish(v)
            if row:rows.append(row+[v])
    Path('train055.json').write_text(json.dumps(rows))
    print('training',j,'hands',2400,'eligible',len(rows),flush=True)

def fit():
    data=collections.defaultdict(list)
    seen=set()
    for j in range(16):
        rows=json.loads(Path(f'train055-{j}/train055.json').read_text())
        for i,t,k,vals,base in rows:
            assert 6200000+j*2400<=i<6200000+(j+1)*2400
            assert i not in seen
            seen.add(i)
            for a,v in vals.items():data[k,a].append((j,v-base))
    rules={};best={};report={}
    for (k,a),x in sorted(data.items()):
        n=len(x)
        if n<80:continue
        mean=statistics.mean(v for _,v in x)
        groups=collections.defaultdict(float)
        for j,v in x:groups[j]+=v-mean
        g=len(groups)
        if g<8:continue
        se=math.sqrt(sum(v*v for v in groups.values())*g/(g-1))/n
        # Conservative selection; independent holdout is mandatory.
        lower=mean-3*se
        report[k+'/'+a]=dict(n=n,mean=mean,cluster_se=se,lower=lower)
        if lower>max(best.get(k,0),.01):
            rules[k]=a;best[k]=lower
    Path('policy055.json').write_text(json.dumps(rules,indent=2))
    Path('fit055.json').write_text(json.dumps(dict(eligible=len(seen),rules=rules,groups=report),indent=2))
    print('selected',rules,flush=True)

def test(j):
    rules=json.loads(Path('policy055.json').read_text())
    rows=[]
    for t in (2,3,4,6):
        name=f'test055-{j}-{t}'
        a=Defense(name);b=Sizing(name,rules)
        for h in range(600):
            i=6400000+j*2400+(2,3,4,6).index(t)*600+h
            seat=h%2
            initial=HoldemState.new(1702600000+i,spec)
            values=[]
            for bot in (a,b):
                bot.begin()
                v=play(initial.clone(),bot,i,t,seat)[0]
                bot.finish(v)
                values.append(v)
            rows.append([i,t,seat,*values,b.edits])
    Path('test055.json').write_text(json.dumps(rows))
    print('holdout',j,len(rows),flush=True)

def report():
    out={}
    blocks=[json.loads(Path(f'test055-{j}/test055.json').read_text()) for j in range(16)]
    assert all(len(b)==2400 for b in blocks)
    assert len({r[0] for b in blocks for r in b})==38400
    for t in (2,3,4,6,'all'):
        subset=[[r for r in b if t=='all' or r[1]==t] for b in blocks]
        deltas=[100*statistics.mean(r[4]-r[3] for r in b) for b in subset]
        mean=statistics.mean(deltas)
        e=2.131*statistics.stdev(deltas)/math.sqrt(len(deltas))
        out[str(t)]=dict(hands=sum(map(len,subset)),base_bb100=100*statistics.mean(r[3] for b in subset for r in b),candidate_bb100=100*statistics.mean(r[4] for b in subset for r in b),delta_bb100=mean,ci95=[mean-e,mean+e],edits=sum(r[5] for b in subset for r in b))
    Path('report055.json').write_text(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2))

if __name__=='__main__':
    phase=sys.argv[1]
    if phase=='fit':fit()
    elif phase=='report':report()
    else: {'train':train,'test':test}[phase](int(os.environ['SHARD']))
