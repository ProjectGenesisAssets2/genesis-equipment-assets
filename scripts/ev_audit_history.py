"""Audit exported Slumbot chip ledger independently of the transport and model."""
import csv, re, statistics as st, json, math
from collections import Counter
from pathlib import Path
def inspect(row):
    seat=int(row['seat'])
    paid=[100,50]
    actors=[]
    fold=None
    for street,chunk in enumerate(row['action'].split('/')):
        if not chunk:continue
        assert street<4
        p=int(street==0)
        offset=0 if not street else max(paid)
        pieces=re.findall(r'b\d+|[cfk]',chunk)
        assert ''.join(pieces)==chunk
        for token in pieces:
            assert fold is None
            if p==seat:actors.append((street,token,paid[p],max(paid)))
            if token=='f':
                assert paid[p]<max(paid)
                fold=p
            elif token=='k':
                assert paid[p]==max(paid)
            elif token=='c':
                assert paid[p]<max(paid)
                paid[p]=max(paid)
            else:
                target=offset+int(token[1:])
                assert max(paid)<target<=20000
                paid[p]=target
            p=1-p
        if fold is None:assert paid[0]==paid[1]
    bb=float(row['net_bb'])
    if fold is not None:
        assert bb==(1 if fold!=seat else -1)*paid[fold]/100
    else:assert bb in (-paid[seat]/100,0,paid[seat]/100)
    return actors

def audit(path):
    with open(path) as f:rows=list(csv.DictReader(f))
    assert len(rows)==10000 and {(int(r['session']),int(r['hand'])) for r in rows}=={(i,j) for i in range(100) for j in range(100)}
    vals=[float(r['net_bb']) for r in rows]
    actions=[a for r in rows for a in inspect(r)]
    totals=[sum(float(r['net_bb']) for r in rows if int(r['session'])==i) for i in range(100)]
    mu=st.mean(totals);hw=1.984*st.stdev(totals)/10
    return dict(hands=len(rows),decisions=len(actions),net=sum(vals),bb100=mu,ci=[mu-hw,mu+hw],
                large=sum(x<=-30 for x in vals),stacks=sum(x==-200 for x in vals),
                gross_won=sum(x for x in vals if x>0),gross_lost=-sum(x for x in vals if x<0),
                by_street={k:dict(Counter(a[1][0] for a in actions if a[0]==k)) for k in range(4)},
                seat_net={p:sum(float(r['net_bb']) for r in rows if r['seat']==p) for p in ('0','1')})
if __name__=='__main__':print(json.dumps(audit('slumbot10k-hands.csv'),indent=2))
