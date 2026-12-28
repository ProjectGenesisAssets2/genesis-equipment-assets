from dolly_final import risk_review,DollyFinal,calibrated_call
import random
# Reproduce the complaint: 63% equity, 4000-chip proposed shove, blinds 100/200.
r=risk_review(0,[4000,4000],[100,200],set(),200,0,.63,3,{0:None,1:None,2:600,3:4000},400)
assert r==(2,500,'resized'),r
# Short opponent: no oversized bet into 100/200 stacks.
r=risk_review(0,[4000,200],[100,100],set(),100,3,.63,3,{1:None,2:300,3:4000},200)
assert r[0]==1 and r[1] is None,r
# A legitimate pot-sized value bet survives.
assert risk_review(0,[4000,4000],[200,200],set(),100,3,.63,2,{1:None,2:600,3:4000},300)==(2,600,'unchanged')
# Calling a priced all-in is not the same as initiating one.
assert risk_review(0,[100,100],[50,100],set(),2,5,.63,1,{0:None,1:None})[0]==1
assert risk_review(0,[100,100],[0,100],set(),2,5,.20,1,{0:None,1:None})[0]==0
rng=random.Random(20261227)
count=0
for n in range(2,11):
    for i in range(2000):
        stacks=[rng.randint(40,4000) for _ in range(n)]
        p=0;paid=[rng.randint(1,s-1) for s in stacks]
        f={j for j in range(1,n) if rng.random()<.2}
        if len(f)==n-1:f.remove(1)
        current=min(stacks[p],max(paid));paid[p]=min(paid[p],current)
        if paid[p]==stacks[p] or current>=stacks[p]:continue
        q=rng.random();top=min(stacks[p],max(stacks[j] for j in range(1,n) if j not in f))
        if current>=top:continue
        minimum=current+1
        targets={1:None,3:stacks[p]}
        if paid[p]<current:targets[0]=None
        if current+1<stacks[p]:targets[2]=min(stacks[p]-1,current+max(1,sum(paid)))
        s,t,why=risk_review(p,stacks,paid,f,2,3,q,3,targets,minimum)
        if t is not None:
            assert minimum<=t<=top
            assert q>=.80 or t<top
            pot=sum(min(x,top) for x in paid)+current-paid[p]
            fraction=1 if q<.70 else 1.5 if q<.90 else 2
            if len([j for j in range(1,n) if j not in f])>1 and q*(n-len(f))>=2.2:fraction=max(fraction,1.5)
            assert t-current<=int(pot*fraction)
        count+=1
print('RISK_FINAL_UNIT',count,'random scenarios + explicit regressions')

# Dead side-pot chips cannot make a weak short-stack call look cheap.
assert risk_review(0,[100,1000,1000],[0,900,900],set(),2,5,.20,1,{0:None,1:None})[0]==0
# Betting-conditioned call estimate can veto an otherwise optimistic uniform estimate.
assert risk_review(0,[400,400],[100,350],set(),2,5,.70,1,{0:None,1:None},call_q=.20)[0]==0

assert 0<calibrated_call(.63,5,True,.4,2,1,20,.5,.5)<1

from opponent_pressure import pressure_features,pressure_veto
x=pressure_features([(1,3,2,50,40,50),(1,4,2,100,140,100)],0,2,4,[70,170],400)
assert x['barrels']==2 and x['cost_bb']==50 and x['size']>0.65
assert pressure_veto(4,.52,.28,.30,x,1)
assert not pressure_veto(4,.82,.28,.30,x,1)
assert not pressure_veto(5,.52,.28,.30,x,1)
assert not pressure_veto(4,.52,.28,.30,x,2)
assert not pressure_veto(4,.52,.55,.30,x,1)
assert not pressure_veto(4,.52,.28,.30,dict(x,cost_bb=2),1)
print('PRESSURE_UNIT passed')
