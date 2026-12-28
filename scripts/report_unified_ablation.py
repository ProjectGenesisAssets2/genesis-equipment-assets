import json,statistics as st,math
from pathlib import Path
from collections import Counter,defaultdict
groups=defaultdict(dict); traces=defaultdict(Counter)
for j in range(5):
    rows=json.loads(Path(f'ablation-{j}/ablation.json').read_text())
    assert len(rows)==4000
    for i,p,v,net,trace in rows:
        assert v not in groups[i,p]
        groups[i,p][v]=(net,trace)
        traces[v].update(r['reason'] for r in trace)
assert len(groups)==5000 and all(len(a)==4 for a in groups.values())
def metrics(x):
    return dict(n=len(x),bb100=100*st.mean(x),net=sum(x),won=sum(v for v in x if v>0),lost=sum(-v for v in x if v<0),large_losses=sum(v<=-30 for v in x),worst=min(x))
out={v:metrics([a[v][0] for a in groups.values()]) for v in ('076','prior','no_value','final')}
out['effects']={v:metrics([a[v][0]-a['prior'][0] for a in groups.values()]) for v in ('no_value','final')}
out['risk']={v:dict(c) for v,c in traces.items()}
by=defaultdict(list)
for a in groups.values():
    r=next((r for r in a['prior'][1] if r['reason']=='value-bet'),None)
    if r:by[str(r['street'])].append(a['no_value'][0]-a['prior'][0])
out['first_value_street_delta']={k:metrics(v) for k,v in by.items()}
print('ABLATED'+json.dumps(out))
Path('ablation-summary.json').write_text(json.dumps(out,indent=2))
