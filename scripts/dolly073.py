"""073 experimental decision module. Receives own cards and public data only."""
from dolly040 import Table as Frozen
from dolly2_math_core import CARDS
from collections import deque
import random,math,eval7,json
from pathlib import Path
from functools import lru_cache

def pots(paid,stacks,folded,p):
    # Conditional scenario: non-folded players match the current price up to stack.
    target=min(max(paid),stacks[p])
    after=[v if i in folded else min(stacks[i],max(paid)) for i,v in enumerate(paid)]
    levels=sorted({min(v,target) for v in after if v})
    prev=0
    for level in levels:
        owners=[i for i,x in enumerate(after) if x>=level]
        rivals=[i for i in owners if i!=p and i not in folded]
        total=len(owners)*(level-prev)
        cost=max(0,level-max(prev,paid[p]))
        yield (total,cost,rivals)
        prev=level

def quality(pair,board):
    if board:return eval7.evaluate([CARDS[c] for c in pair+board])
    x,y=sorted(c//4 for c in pair)
    return x+2*y+12*(x==y)+3*(pair[0]%4==pair[1]%4)-max(0,y-x-2)

def estimate(h,b,profile,layers,draws=64):
    # Approximate a tighter range by selecting a stronger of two candidate hands.
    # All rivals and layers in a draw share a single deck and board.
    remaining=[i for i in range(52) if i not in h+b]
    rng=random.Random(repr((tuple(sorted(h)),tuple(sorted(b)),tuple(profile),draws)))
    heads={p:0. for p in profile}
    shares=[0.]*len(layers)
    for _ in range(draws):
        deck=rng.sample(remaining,len(profile)*4+5-len(b))
        pairs={}
        for j,(p,bias) in enumerate(profile.items()):
            a=tuple(deck[4*j:4*j+2])
            alt=tuple(deck[4*j+2:4*j+4])
            if rng.random()<bias and quality(alt,b)>quality(a,b):a=alt
            pairs[p]=a
        board=[CARDS[x] for x in b+tuple(deck[4*len(profile):])]
        own=eval7.evaluate(board+[CARDS[x] for x in h])
        ranks={p:eval7.evaluate(board+[CARDS[x] for x in pair]) for p,pair in pairs.items()}
        for p,v in ranks.items():heads[p]+=(own>v)+.5*(own==v)
        for j,(_,_,ids) in enumerate(layers):
            if all(own>=ranks[o] for o in ids):
                shares[j]+=1/(1+sum(own==ranks[o] for o in ids))
    return {p:v/draws for p,v in heads.items()},[v/draws for v in shares]

class Table073(Frozen):
    def __init__(self,n,name,policy=None,snapshot=None):
        super().__init__(n,name,snapshot['core'] if snapshot else None)
        self.policy=policy or {}
        self.memo={k:deque(v,maxlen=48) for k,v in (snapshot['public'] if snapshot else {}).items()}
    def snapshot(self):
        return dict(core=self.checkpoint(),public={k:list(v) for k,v in self.memo.items()})
    def observe(self,ids,history):
        # Evict identities that left the table, retain histories across seat moves.
        self.memo={u:self.memo.get(u,deque(maxlen=48)) for u in ids if u!='D'}
        for u,q in self.memo.items():
            acts=[a for uid,street,a in history if uid==u]
            if acts:q.append([int(acts[0]==1),int(any(x>=2 for x in acts)),int(acts[-1]==0)])
    def inputs(self,h,b,f,c,legal,ids,hist,base):
        p=self.seat
        assert len(set(ids))==len(ids)==self.n and ids[p]=='D'
        cost=min(max(c),self.stacks[p])-c[p]
        rivals=[i for i in range(self.n) if i not in f and i!=p]
        profile={}
        aggression=[];calls=[];folds=[];pressure=1.
        for i in rivals:
            q=self.memo.get(ids[i],())
            a,l,d=[(sum(x[k] for x in q)+prior)/(len(q)+8) for k,prior in ((1,2),(0,4),(2,3))]
            aggression.append(a);calls.append(l);folds.append(d)
            bets=sum(u==ids[i] and m>=2 for u,st,m in hist)
            profile[i]=min(.95,(.5+.5*(1-a)) if bets else .23*(1-l) if c[i]>0 else 0.)
            if c[i]<self.stacks[i]:pressure*=1-a
        layers=list(pots(c,self.stacks,f,p))
        assert sum(x[1] for x in layers)==cost
        heads,shares=estimate(tuple(h),tuple(b),profile,layers)
        value=[pool*q-fee for (pool,fee,_),q in zip(layers,shares)]
        total=sum(x[0] for x in layers)
        margin=sum(value)/total
        live=len(rivals)
        limps=sum(1 for u,st,m in hist if st==0 and m==1 and u!='D') if not any(st==0 and m>=2 for u,st,m in hist) else 0
        left=sum(i not in f and i!=p and c[i]<self.stacks[i] and not any(uid==ids[i] and st==len(b) for uid,st,_ in hist) for i in range(self.n))
        x=[1,margin,margin*margin,shares[0],min(heads.values()),sum(heads.values())/live,
            shares[-1],sum(value[1:])/total,cost/total,cost/(self.stacks[p]-c[p]),c[p]/self.stacks[p],
            left/live,live/9,(p in (0,1)),p/max(1,self.n-1),min(limps,4)/4,limps>=2,
            max(aggression),sum(calls)/live,sum(folds)/live,1-pressure,
            any(c[i]==self.stacks[i] for i in rivals),len(b)==4,len(b)==5,
            math.log1p(total/self.bb),margin*live,margin*cost/total]
        opts=[a for a in legal if a!=base and a!=3]
        to=sum(c)+2*max(c)-c[p]
        if 2 in opts and (to>=self.stacks[p] or to>max(self.stacks[i] for i in rivals) or to>max(c)+.75*(self.stacks[p]-max(c)) and shares[0]<.8):opts.remove(2)
        tag=f'{int(bool(b))}.{int(cost>0)}.{base}'
        self.detail=dict(heads=heads,pots=layers,equity=shares,net=value,limps=limps,pressure=1-pressure)
        return tag,list(map(float,x)),opts
    def choose(self,tag,x,opts):
        best=0
        choice=None
        for a in opts:
            rule=self.policy.get(tag+'.'+str(a))
            if not rule:continue
            z=[max(-4,min(4,(v-m)/s)) for v,m,s in zip(x,rule['mu'],rule['sd'],strict=True)]
            raw,trim=[sum(c*v for c,v in zip(w,z,strict=True)) for w in rule['w']]
            if raw>best and trim>rule['threshold']:choice,best=a,raw
        return choice
