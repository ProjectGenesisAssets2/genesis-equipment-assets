"""Summarize frozen history experiment. Reads only published CSV / JSON results."""
import csv,json,statistics,math,sys
from collections import defaultdict,Counter
from pathlib import Path
from scipy.stats import t

folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path('research/dolly-training')
records=defaultdict(dict)
def stats(values):
    n=len(values)
    assert n>=2 and all(map(math.isfinite,values))
    avg=statistics.mean(values)
    error=t.ppf(.975,n-1)*statistics.stdev(values)/math.sqrt(n)
    return (avg,avg-float(error),avg+float(error))

def field(rows):
    return lambda key:sum(r[key] for r in rows)

def process(seats,kind,phase):
    chosen=[]
    ref=[]
    context=[]
    for j in range(12):
        current=records[seats,kind,j]
        assert set(current)=={0,1}
        rows=[current[k] for k in phase]
        chosen+=rows
        f=field(rows)
        ref.append(f('loss_fixed')/f('public_actions'))
        context.append(f('loss_history')/f('public_actions'))
    v=field(chosen)
    delta,lo,hi=stats([b-a for a,b in zip(ref,context)])
    return dict(seats=seats,regime=kind,part='whole' if len(phase)==2 else str(phase[0]),
       hands=v('hands'),compared=v('exposed'),decisions=v('paired'),changed=v('different_hands'),
       change_pct=100*v('different_hands')/v('exposed'),public_actions=v('public_actions'),
       fixed=statistics.mean(ref),history=statistics.mean(context),delta=delta,low95=lo,high95=hi)

kinds=['stable','changing']
train=0
fit_actions=0
for n in range(2,11):
    p=json.loads((folder/f'prior-{n}.json').read_text())
    assert p['seats']==n and p['fit_hands']==2000 and p['fit_actions']==sum(sum(r[-3:]) for r in p['rows'])
    train+=p['fit_hands']
    fit_actions+=p['fit_actions']
    with (folder/f'blocks-{n}.csv').open() as inp:
        count=0
        for r in csv.DictReader(inp):
            count+=1
            assert int(r.pop('seats'))==n
            label=r.pop('regime')
            index=int(r.pop('block'))
            half=int(r.pop('half'))
            assert 0<=index<12 and label in kinds and half in (0,1)
            d={k:float(x) if k.startswith('loss') else int(x) for k,x in r.items()}
            assert d['hands']==125 and 0<=d['different_hands']<=d['exposed']<=d['hands']
            assert d['public_actions']>0 and d['paired']>=d['exposed']
            dest=records[n,label,index]
            assert half not in dest
            dest[half]=d
        assert count==48
rows=[process(n,kind,phase) for n in range(2,11) for kind in kinds for phase in ((0,1),(0,),(1,))]
with (folder/'results.csv').open('w',newline='') as out:
    w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
main=[r for r in rows if r['part']=='whole']
result={'fit_hands':train,'fit_actions':fit_actions}
for key,subset in [('all',main),('two',[r for r in main if r['seats']==2]),('multi',[r for r in main if r['seats']>2])]+[(k,[r for r in main if r['regime']==k]) for k in kinds]:
    f=field(subset)
    result[key]={k:f(k) for k in ('hands','public_actions','compared','decisions','changed')}
    result[key].update(negative=sum(r['high95']<0 for r in subset),positive=sum(r['low95']>0 for r in subset),cells=len(subset))
assert result['all']['hands']==54000 and train==18000
(folder/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
