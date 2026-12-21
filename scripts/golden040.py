import random,json
from dolly040 import Table
from dolly2_math_core import equity_features
from pathlib import Path
r=random.Random(200406)
tests=[]
for n in range(2,11):
 for j in range(160):
    s=[r.choice([40,100,200,400,800]) for i in range(n)] if j%3 else [200]*n
    paid=[min(x,r.choice([0,1,2,4,6,12,32,100,200])) for x in s]
    paid[1]=max(2,paid[1])
    paid[0]=min(s[0]-1,paid[0],max(paid[1:]))
    f=[i for i in range(2,n) if r.random()<.35]
    cards=r.sample(range(52),7)
    h=sorted(cards[:2]);b=sorted(cards[2:2+[0,3,4,5][j%4]])
    legal=[1]
    if max(paid)>paid[0]:legal.append(0)
    if s[0]>max(paid) and j%5:
        legal.append(3)
        if sum(paid)+2*max(paid)-paid[0]<s[0]:legal.append(2)
    a=Table(n,'golden');a.begin(0,s,2)
    first=j%7!=0
    if not first:a.exposure=0
    action=a.decide(h,b,f,paid,legal)
    q=float(equity_features(tuple(h),tuple(b),n-1-len(f),96)[0])
    tests.append([dict(s=s,c=paid,f=f,h=h,b=b,legal=legal,first=first),action,q])
Path('golden.json').write_text(json.dumps(tests))
print('040 frozen',len(tests))
