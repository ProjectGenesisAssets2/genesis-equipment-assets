"""Independent per-hand/accounting and interval checks across frozen sessions."""
from pathlib import Path
from statistics import mean,stdev
import math,json,hashlib
reports=[]
sessions=[]
digests=set()
for prefix in ['long044','confirm044']:
    d=json.loads(Path(prefix+'.json').read_text())
    net=[]
    for j in range(5):
        h=json.loads(Path(f'{prefix}-{j}/hands.json').read_text())['hands']
        assert len(h)==200
        signature=hashlib.sha256(json.dumps([[r['action'],r['winnings_chips'],r['client_pos']] for r in h]).encode()).hexdigest()
        assert signature not in digests
        digests.add(signature)
        assert all(r['memory']['version']==44 and r['memory']['index']==k+1 for k,r in enumerate(h))
        assert sum(r['client_pos'] for r in h)==100
        net.append(sum(r['winnings_chips'] for r in h))
        sessions.append(h)
    assert d['by_session']==net and d['total']['net']==sum(net)
    reports.append(d)
def tally(groups):
    hands=sum(groups,[])
    x=[r['winnings_chips'] for r in hands]
    nets=[sum(r['winnings_chips'] for r in h) for h in groups]
    assert len(set(r['memory']['session'] for r in hands))==len(groups)
    rate=mean(nets)/200
    w=(2.262157163 if len(groups)==10 else 2.776445105)*stdev(nets)/math.sqrt(len(groups))/200
    return dict(hands=len(hands),net=sum(x),bb100=rate,ci95=[rate-w,rate+w],sessions=nets,
        without_full=sum(y for y in x if abs(y)<20000),wins=x.count(20000),busts=x.count(-20000),
        bySeat=[sum(r['winnings_chips'] for r in hands if r['client_pos']==i) for i in (0,1)],
        decisions=sum(len(r['decisions']) for r in hands),edits=sum(r['edits'] for r in hands),
        positive=sum(r>0 for r in nets))
out=dict(initial=tally(sessions[:5]),replication=tally(sessions[5:]),combined=tally(sessions))
assert out['combined']['decisions']==sum(r['verified'] for r in reports)
print(out)
Path('aggregate044.json').write_text(json.dumps(out,indent=2))
