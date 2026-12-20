import csv,json,pathlib,statistics,math
rows=[]
for j in range(10):
    with open(f'reports/holdem023-{j}/pairs.csv') as f:rows.extend([list(map(float,r)) for r in csv.reader(f)])
assert [(r[0],r[1],r[3]) for r in rows]==[(i,s,v) for i in range(10000) for s in (0,1) for v in (19,23)]
assert len(set(r[2] for r in rows))==10000
assert all(len(set(r[2] for r in rows[i:i+4]))==1 for i in range(0,len(rows),4))
def stats(v):
    pairs=[50*(a+b) for a,b in zip(v[::2],v[1::2])]
    m=statistics.mean(pairs);e=1.96*statistics.stdev(pairs)/100
    return [m,m-e,m+e]
output={}
for version in (19,23):
    r=[x for x in rows if x[3]==version]
    v=[x[4] for x in r]
    assert all(-200<=x<=200 for x in v)
    g=sum(max(x,0) for x in v);l=sum(max(-x,0) for x in v)
    output[version]=dict(hands=len(v),net=sum(v),bb100_ci=stats(v),gains=g,losses=l,ratio=g/l,
        margin_ci=stats([min(x,0)*1.3+max(x,0) for x in v]),seats=[sum(v[i::2]) for i in (0,1)],
        shoves=sum(x[5] for x in r),half=sum(x[6] for x in r),privacy=sum(x[7] for x in r),busts=v.count(-200))
output['delta']=stats([y[4]-x[4] for x,y in zip(rows[::2],rows[1::2])])
print('RESULT023 '+json.dumps(output))
pathlib.Path('summary.json').write_text(json.dumps(output,indent=2))
with open('all.csv','w',newline='') as f:csv.writer(f).writerows(rows)
