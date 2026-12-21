import json,numpy as np
from pathlib import Path
hands=json.loads(Path('live027/live027.json').read_text())['hands']
assert [h['hand'] for h in hands]==list(range(len(hands)))
out={}
for ver in (23,26):
    rows=[h for h in hands if h['version']==ver]
    v=np.array([h['winnings_chips'] for h in rows])/100
    if not len(v):continue
    assert max(abs(v))<=200
    out[ver]=dict(count=len(v),net=float(v.sum()),wins=int((v>0).sum()),ties=int((v==0).sum()),
        bb_seat=sum(h['client_pos']==0 for h in rows),full_loss=int((v==-200).sum()),
        eligible=sum(any(d['key'] for d in h['decisions']) for h in rows))
    print(ver,out[ver])
    for h in rows:
        if abs(h['winnings_chips'])>=5000: print(h)
if len(hands)==200:
    diff=[]
    for i in range(0,200,4):
        r=hands[i:i+4]
        assert len({(h['version'],h['client_pos']) for h in r})==4
        diff.append(sum(h['winnings_chips']*(1 if h['version']==26 else -1) for h in r)/2)
    out['delta_bb100_approx95']=(np.mean(diff)+np.array([0,-1,1])*2.01*np.std(diff,ddof=1)/np.sqrt(50)).tolist()
    print(out['delta_bb100_approx95'])
Path('live027/summary.json').write_text(json.dumps(out,indent=2))
