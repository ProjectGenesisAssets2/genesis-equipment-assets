"""Reconcile all tournament logs with the frozen protocol. Input is raw/*.csv and raw/check-*.json."""
import csv, io, json, sys, re, hashlib, statistics, random, zipfile
from decimal import Decimal
from collections import defaultdict,Counter
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.stats import t


root=Path('raw')
out=Path('report')
out.mkdir(exist_ok=True)
def emit(name,raw):
    (out/name).write_bytes(raw)
def save(name,data):
    txt=json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False)
    emit(name+'.json',(txt+'\n').encode())
    print(name+'='+txt)
def encode(rows):
    buf=io.StringIO()
    wr=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    wr.writeheader()
    wr.writerows(rows)
    return buf.getvalue().encode()

@lru_cache(None)
def fp(seed):
    return hashlib.sha256(bytes(np.random.default_rng(seed).permutation(52).astype(np.uint8))).hexdigest()

def cents(r):
    net=Decimal(r['bb'])*100
    assert net==int(net) and abs(net)<=20000
    return int(net)

def score(rows):
    values=[cents(r) for r in rows]
    return dict(n=len(rows),net=sum(values)/100,won=sum(max(v,0) for v in values)/100,
        lost=-sum(min(v,0) for v in values)/100,loss30=sum(v<=-3000 for v in values),
        stacks=sum(v==-20000 for v in values))

def ci(v):
    m=statistics.mean(v)
    d=statistics.stdev(v)*t.ppf(.975,len(v)-1)/len(v)**.5
    return [round(float(x),5) for x in (m,m-d,m+d)]

def validate_line(r):
    # ACPC r means total commitment across all streets. Reconcile fold payoffs
    # and showdown magnitude independently, including uncalled increments.
    paid=[100,50]
    decisions=0
    seat=int(r['seat'])
    folded=None
    streets=r['line'].split('/')
    assert streets[0]==r['pre'] and len(streets)<=4
    for j,street in enumerate(streets):
        tokens=re.findall('r[0-9]+|c|f',street)
        assert ''.join(tokens)==street
        for i,token in enumerate(tokens):
            assert folded is None
            p=(int(j==0)+i)%2
            decisions+=int(p==seat)
            if token=='f':
                assert paid[p]<max(paid)
                folded=p
            elif token=='c':paid[p]=max(paid)
            else:
                size=int(token[1:])
                assert max(paid)<size<=20000
                paid[p]=size
    assert decisions==int(r['decisions'])
    if folded is None:
        assert paid[0]==paid[1] and abs(cents(r)) in (0,paid[0])
    else:assert cents(r)==paid[folded]*(-1 if folded==seat else 1)


def response(r):
    if r['seat']!='1' or r['pre']!='r200r600c':return ''
    t=re.findall('r[0-9]+|c|f',r['line'].split('/')[1])
    if t[0]!='r1400':return ''
    return t[1]

def metrics(rows):
    spot=[r for r in rows if response(r)]
    changes=[r for r in rows if int(r['change'])]
    return dict(**score(rows),trials=len(spot),actions=dict(Counter(response(r)[0] for r in spot)),
        node_net=score(spot)['net'],decisions=sum(int(r['decisions']) for r in rows),
        translated=sum(int(r['translated']) for r in rows),
        interventions=len(changes),btn=score([r for r in rows if r['seat']=='1'])['net'],
        threebets=sum(r['seat']=='1' and r['pre'].startswith('r200r600') for r in rows))

def by_response(rows):
    pool=defaultdict(list)
    for r in rows:
        if not int(r['change']):continue
        tokens=re.findall('r[0-9]+|c|f',r['line'].split('/')[1])
        assert tokens[1] in ['r2800','c','f']
        label=('raise_'+tokens[2][0]) if tokens[1]=='r2800' else tokens[1]
        pool[label].append(r)
    return {k:dict(**score(rr),above_fold=sum(cents(r)+600 for r in rr)/100) for k,rr in pool.items()}

