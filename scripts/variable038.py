"""Public FCPA decision policy for variable starting stacks, 2-10 seats."""
from multi035 import Multi
from dolly2_math_core import equity_features,showdown_payouts
import math,bisect,copy

def layers(paid,folded,hero,cost):
    c=list(paid)
    c[hero]+=cost
    last=0
    for value in sorted(set(min(x,c[hero]) for x in c if x)):
        if value<=last:continue
        owners=[i for i,x in enumerate(c) if x>=value]
        opponents=sum(i!=hero and i not in folded for i in owners)
        yield (value-last)*len(owners),opponents
        last=value

def settle(paid,folded,ranks,order):
    """Integer settlement. Order is host-supplied odd-chip priority, per layer."""
    n=len(paid)
    if not 2<=n<=10 or sorted(order)!=list(range(n)) or len(ranks)!=n or not set(folded)<=set(range(n)):raise ValueError('Seats')
    if any(type(v)!=int or v<0 for v in paid):raise ValueError('Chips')
    result=[0]*n
    prev=0
    for v in sorted(set(paid)-{0}):
        owners=[p for p in order if paid[p]>=v]
        pot=(v-prev)*len(owners);prev=v
        if len(owners)==1:result[owners[0]]+=pot;continue
        eligible=[p for p in owners if p not in folded]
        if not eligible:raise ValueError('Missing eligible player')
        best=max(ranks[p] for p in eligible)
        winners=[p for p in eligible if ranks[p]==best]
        share,odd=divmod(pot,len(winners))
        for j,p in enumerate(winners):result[p]+=share+int(j<odd)
    if sum(result)!=sum(paid):raise ArithmeticError('Conservation')
    return result

class Table:
    def __init__(self,n,identity,memory=None,adaptive=True):
        if type(n)!=int or not 2<=n<=10 or not isinstance(identity,str) or not identity:raise ValueError('Table')
        self.n=n;self.identity=identity;self.adaptive=adaptive
        self.rows=Multi.load(n).rows if n>2 else {}
        self.data={};self.count=0;self.seat=None
        if memory is not None:
            if (memory['version'],memory['n'],memory['id'])!=(38,n,identity):raise ValueError('Wrong checkpoint')
            self.count=memory['count'];self.data=copy.deepcopy(memory['data'])
            if type(self.count)!=int or self.count<0:raise ValueError('Hand count')
            for k,(m,total) in self.data.items():
                if type(m)!=int or not 0<m<=self.count or not math.isfinite(total) or abs(total)>m*3+1e-6:raise ValueError('Bad memory')
    def begin(self,seat,stacks,bb):
        if self.seat is not None or type(seat)!=int or seat not in range(self.n):raise ValueError('Seat')
        if type(bb)!=int or bb<1 or len(stacks)!=self.n or any(type(x)!=int or x<=0 for x in stacks):raise ValueError('Stacks')
        self.seat=seat;self.stacks=tuple(stacks);self.bb=bb;self.trace={};self.edits=0
    def decide(self,hole,board,folded,paid,legal):
        p=self.seat;n=self.n;f=set(folded)
        if p is None or not f<=set(range(n)) or p in f or len(f)>=n-1:raise ValueError('Active players')
        if len(paid)!=n or any(type(x)!=int or x<0 or x>y for x,y in zip(paid,self.stacks)) or paid[p]==self.stacks[p]:raise ValueError('Paid')
        cost=min(max(paid),self.stacks[p])-paid[p]
        if 1 not in legal or not set(legal)<=set(range(4)) or (0 in legal)!=bool(cost):raise ValueError('Legal menu')
        h,b=tuple(sorted(hole)),tuple(sorted(board))
        live=n-1-len(f)
        def eq(k):return float(equity_features(h,b,k,96)[0]) if k else 1.
        q=eq(live)
        portions=list(layers(paid,f,p,cost))
        pool=sum(v for v,k in portions)
        if not pool:raise ValueError('Empty pot')
        # Pending active players can still join layers above their current commitment.
        after=list(paid);after[p]+=cost
        levels=sorted(set(min(x,after[p]) for x in after if x))
        weighted=sum(v*eq(k+sum(i not in f and i!=p and paid[i]<level<=self.stacks[i] for i in range(n))) for (v,k),level in zip(portions,levels))/pool
        odds=cost/pool
        bucket=bisect.bisect_right([.55,.85,1.1,1.45,2.0],q*(live+1))
        margin=bisect.bisect_right([-.12,-.03,.03,.12],weighted-odds)
        street=0 if not b else 2 if len(b)==5 else 1
        price=0 if not cost else 3 if paid[p]+cost==self.stacks[p] or any(i not in f and c==max(paid)==self.stacks[i] for i,c in enumerate(paid)) else 1 if odds<.2 else 2
        key=f'{street}/{price}/{bucket}/{margin if cost else 0}'
        a=0 if cost and weighted<odds else 1
        if 2 in legal and q*(live+1)>1.7 and weighted>odds+.1:a=2
        a=next((x for x in self.rows.get(key,[]) if x in legal),a)
        if cost and len({self.stacks[i] for i in range(n) if i not in f})>1 and price==3:
            a=int(weighted>=odds)
        if self.adaptive and cost and a==1:
            context=f'{street}/{price}/{margin}'
            m,total=self.data.get(context,(0,0.))
            # Compare observed continuation return to folding with sunk chips excluded.
            if m>=12 and total/(m+12)<-.045 and margin<=2 and self.count%8!=0:
                a=0;self.edits+=1
            else:self.trace.setdefault(context,(paid[p],pool))
        return a
    def finish(self,net):
        if self.seat is None or not math.isfinite(net) or not -self.stacks[self.seat]<=net<=sum(self.stacks)-self.stacks[self.seat]+1e-7:raise ValueError('Net chips')
        for k,(sunk,pool) in self.trace.items():
            m,t=self.data.get(k,(0,0.))
            self.data[k]=[m+1,t+max(-3,min(3,(net+sunk)/pool))]
        self.count+=1;self.seat=None
    def checkpoint(self):
        if self.seat is not None:raise RuntimeError('Unfinished hand')
        return dict(version=38,n=self.n,id=self.identity,count=self.count,data=copy.deepcopy(self.data))
