"""Read existing verified results only. Never contact the opponent."""
from pathlib import Path
import json,statistics
from collections import Counter
batches=set()
hands=[]
blocks=[]
for f in sorted(Path('raw').glob('slumbot10k-*/slumbot-final.json')):
    r=json.loads(f.read_text())
    assert r['verified'] is True and r['version']=='final'
    assert r['batch'] not in batches and len(r['hands'])==100
    assert len(set(h['hand'] for h in r['hands']))==100
    batches.add(r['batch'])
    hands.extend(r['hands'])
    blocks.append(sum(h['bb'] for h in r['hands']))
assert len(batches)==100 and len(hands)==10000
v=[h['bb'] for h in hands]
risk=Counter(a['reason'] for h in hands for a in h['risk'])
ds=sum(len(h['decisions']) for h in hands)
est=statistics.mean(blocks)
hw=1.984217*statistics.stdev(blocks)/10
s=dict(n=len(v),net=sum(v),rate=est,ci95=[est-hw,est+hw],gross_won=sum(max(z,0) for z in v),
       gross_lost=-sum(min(z,0) for z in v),large=sum(z<=-30 for z in v),stacks=sum(z==-200 for z in v),
       decisions=ds,risk=risk,unchanged_pct=100*risk['unchanged']/ds)
t=json.dumps(s)
print('HISTORY='+t)
Path('historical.json').write_text(t+'\n')
