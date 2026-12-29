"""Tail and depth diagnostics, descriptive only. Run next to the 27 panel CSVs."""
from collections import defaultdict
from statistics import mean
import csv, json
from pathlib import Path

def analyze():
    groups=defaultdict(lambda:defaultdict(list))
    for s in range(27):
        with open(f'panel-{s}.csv') as f:
            for r in csv.DictReader(f):
                arm=r['arm']
                value=float(r['bb'])
                key='primary' if s<18 else 'unseen'
                for name in [key,key+'-depth-'+r['depth'],key+'-seats-'+r['n']]:
                    groups[name][arm].append(value)
    result={}
    for name,arms in groups.items():
        ref=arms['076']
        out={}
        for arm,vals in arms.items():
            d=[x-y for x,y in zip(vals,ref,strict=True)]
            k=max(1,len(vals)//100)
            out[arm]=dict(hands=len(vals),bb100=100*mean(vals),worst_1pct_mean=mean(sorted(vals)[:k]),
                          vs076_no_best_one_pct=100*mean(sorted(d)[:-k]),
                          vs076_clipped20=100*mean(max(-20,min(20,x))-max(-20,min(20,y))
                                                   for x,y in zip(vals,ref,strict=True)))
        result[name]=out
    return result
if __name__=='__main__':
    Path('tails.json').write_text(json.dumps(analyze(),indent=2))
