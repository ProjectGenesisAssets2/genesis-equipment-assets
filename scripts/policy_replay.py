"""Check all scorecards from versioned CSV alone, without GitHub or a poker engine."""
from pathlib import Path
from statistics import mean,stdev
from math import sqrt
from scipy.stats import t
import csv,json
from collections import Counter

def ci(samples):
    avg=mean(samples)
    radius=t.ppf(.975,len(samples)-1)*stdev(samples)/sqrt(len(samples))
    return [round(float(x),5) for x in (avg,avg-radius,avg+radius)]

root=Path(__file__).resolve().parents[1]/'research/dolly-policy'
seen=set()
for folder in [root,root/'family']:
    summary=json.loads((folder/'summary.json').read_text())
    blocks=list(csv.DictReader((folder/'blocks.csv').open()))
    assert len(blocks)==160
    arms=list(blocks[0])[3:]
    assert set(arms)==({'acpc','memory','blind'} if folder==root else {'acpc','memory','family','masked'})
    hands=0
    decks=set()
    for opp,score in summary['results'].items():
        rows=list(csv.DictReader((folder/f'paired-{opp}.csv').open()))
        expected=[r for r in blocks if r['opponent']==opp]
        keys={(int(r['deal']),int(r['seat'])) for r in rows}
        assert len(keys)==len(rows)
        deals=Counter(d for d,s in keys)
        assert set(deals.values())==({2} if opp in ('final','holdem') else {1})
        assert set(deals).isdisjoint(decks)
        decks.update(deals)
        hands+=len(rows)
        rates={}
        for arm in arms:
            metric=score[arm]
            values=[int(r[arm+'_chips']) for r in rows]
            assert len(values)==metric['hands']
            assert metric['decisions']==sum(int(r[arm+'_decisions']) for r in rows)
            assert metric['edits']==sum(int(r[arm+'_edited']) for r in rows)
            assert sum(values)/100==metric['net']
            assert sum(max(v,0) for v in values)/100==metric['gross_won']
            assert -sum(min(v,0) for v in values)/100==metric['gross_lost']
            assert sum(v<=-3000 for v in values)==metric['loss30']
            assert values.count(-20000)==metric['stacks']
            rates[arm]=[]
            for i,b in enumerate(expected):
                group=[v for r,v in zip(rows,values) if int(r['block'])==i]
                assert len(group)==int(b['hands']) and int(b['block'])==i
                value=mean(group)
                assert abs(float(b[arm])-value)<1e-6
                rates[arm].append(value)
            assert ci(rates[arm])==metric['rate_ci']
        for k,v in score.items():
            if k in arms:continue
            a,b=k.split('-')
            assert ci([u-w for u,w in zip(rates[a],rates[b],strict=True)])==v
            print(folder.name,opp,k,v)
    assert len(decks)==25000 and hands==35000 and decks.isdisjoint(seen)
    seen.update(decks)
print('Validated both trials from committed CSV',len(seen),'unique deal seeds')
