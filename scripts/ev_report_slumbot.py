"""Summarize only verified, complete sessions; never count a partial run as 10k."""
import json,math,csv,os
version=os.environ.get('EV_OBJECTIVE','ev')
from pathlib import Path
from statistics import mean,stdev
from collections import Counter
sessions=[];seen=set();risk=Counter()
for p in sorted(Path('.').glob('slumbot-ev-*/slumbot-ev.json')):
    x=json.loads(p.read_text());b=x['batch']
    assert b not in seen and 0<=b<100 and x['version']==version
    seen.add(b)
    if not x['verified']:continue
    rows=x['hands'];assert len(rows)==100 and [h['hand'] for h in rows]==list(range(100))
    assert all(h['seat'] in (0,1) and -200<=h['bb']<=200 for h in rows)
    for h in rows:
        assert len(h['risk'])==len(h['decisions'])
        risk.update(r['reason'] for r in h['risk'])
    sessions.append((b,rows))
sessions.sort();vals=[h['bb'] for _,rows in sessions for h in rows]
m=[sum(h['bb'] for h in rows) for _,rows in sessions]
mu=mean(m) if m else None
# Cluster by independent 100-hand session; asymptotic 95% only for >=30 clusters.
half=1.984*stdev(m)/math.sqrt(len(m)) if len(m)>=30 else None
out=dict(version=version,requested=10000,completed=len(vals),verified_sessions=len(m),complete=len(vals)==10000,netBB=sum(vals),bb100=mu,ci95_approx=[mu-half,mu+half] if half is not None else None,gross_won=sum(max(0,x) for x in vals),gross_lost=sum(min(0,x) for x in vals),large_losses=sum(x<=-30 for x in vals),stack_losses=sum(x<=-200 for x in vals),win_rate=sum(x>0 for x in vals)/len(vals) if vals else None,seat_counts=dict(Counter(str(h['seat']) for _,rows in sessions for h in rows)),risk=dict(risk),method='100 independent 100-hand sessions, fresh opponent memory each session; not one continuous session. Session-cluster interval; partial results descriptive.')
if out['complete']:
    from scipy.stats import t
    prev=[0.]*100
    with open('prior/slumbot10k-hands.csv') as f:
        rows=list(csv.DictReader(f))
        assert len(rows)==10000 and len({(r['session'],r['hand']) for r in rows})==10000
        for row in rows:prev[int(row['session'])]+=float(row['net_bb'])
    assert sum(prev)==-3681
    v1,v2=stdev(prev)**2/100,stdev(m)**2/100
    df=(v1+v2)**2/(v1*v1/99+v2*v2/99)
    hw=t.ppf(.975,df)*math.sqrt(v1+v2)
    delta=mu-mean(prev)
    out.update(delta=delta,delta_ci=[delta-hw,delta+hw],paired=False)
Path('slumbot-ev-summary.json').write_text(json.dumps(out,indent=2))
with open('slumbot-ev-hands.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['session','hand','seat','net_bb','action'])
    for b,rows in sessions:
        for h in rows:w.writerow([b,h['hand'],h['seat'],h['bb'],h['action']])
print('SLUMBOT10K'+json.dumps(out),flush=True)
assert out['complete'], 'incomplete benchmark; see saved partial report'
