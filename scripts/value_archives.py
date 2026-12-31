"""Verify public match archives, session coverage, comparable margins and gross amounts."""
import io,csv,json,math,hashlib
from collections import defaultdict
from zipfile import ZipFile
from statistics import variance,mean
from scipy.stats import t

archives={"base":{"run":52353009957,"artifact":18144215114,"sha256":"9b84757db10a7c124ce7364aa62c3a9dfb3eb685b5965c84858f1a9bf0bccb82"},"ev":{"run":52599889120,"artifact":18232777492,"sha256":"cd4e930a0230029220ca2684c4af8984e05a200db50c055b113e05ed166a0da7"},"down":{"run":52600904444,"artifact":18291639498,"sha256":"7580816f667f2e8914087f9f8e827af8cfb580f4bacf4be61b9d5ddbdd9ef35d"}}
result={}
def interval(x,y=None):
    if y is None:
        v=variance(x)/len(x)
        d=len(x)-1
        m=mean(x)
    else:
        a,b=variance(x)/len(x),variance(y)/len(y)
        v=a+b
        d=v*v/(a*a/(len(x)-1)+b*b/(len(y)-1))
        m=mean(x)-mean(y)
    diff=t.ppf(.975,d)*math.sqrt(v)
    return [m,m-diff,m+diff]

for name,a in archives.items():
    path=name+'.zip'
    with open(path,'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()==a['sha256']
    z=ZipFile(path)
    report=json.loads(z.read(next(f for f in z.namelist() if f.endswith('-summary.json'))))
    sessions=defaultdict(dict)
    for r in csv.DictReader(io.TextIOWrapper(z.open(next(f for f in z.namelist() if f.endswith('hands.csv'))))):
        s,h=int(r['session']),int(r['hand'])
        assert h not in sessions[s]
        sessions[s][h]=float(r['net_bb'])
    missing={95} if name=='down' else set()
    assert set(sessions)==set(range(100))-missing
    assert all(set(hands)==set(range(100)) for hands in sessions.values())
    values=[r for hands in sessions.values() for r in hands.values()]
    totals=[sum(hands.values()) for s,hands in sorted(sessions.items())]
    for k,v in dict(completed=len(values),verified_sessions=len(totals),netBB=sum(values),
                    bb100=mean(totals),gross_won=sum(x for x in values if x>0),
                    gross_lost=sum(x for x in values if x<0),large_losses=sum(x<=-30 for x in values),
                    stack_losses=values.count(-200)).items():
        assert abs(v-report[k])<1e-7
    if name=='base':base=totals
    risk=report['risk']
    result[name]=dict(**a,summary=report,ci95_student=interval(totals),
            independent_delta_welch=interval(totals,base) if name!='base' else None,
            missing=sorted(missing),interventions=sum(risk.values())-risk['unchanged'],
            decisions=sum(risk.values()),intervention_rate=1-risk['unchanged']/sum(risk.values()))
print(json.dumps(result,indent=2))