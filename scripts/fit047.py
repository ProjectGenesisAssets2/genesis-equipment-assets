"""Fit a prefix of weak hands only against a limp raise to 3 BB."""
from pathlib import Path
import json
bands=json.loads(Path('research/dolly2-045/bands.json').read_text())
plan={'open':{},'defend':{}}
for k in range(6):
    count=0
    for series in ('long044','confirm044'):
        rows=[bands[series+'band_'+str(i)] for i in range(k+1)]
        n=sum(r[0] for r in rows)
        count+=rows[-1][0]
        # Conservative sensitivity check: replace full-stack outcomes with zero.
        if n<40 or any(sum(r[col] for r in rows)>=-100*n for col in (1,5)):break
    else:
        plan['defend']={str(i)+'/limp/0':True for i in range(k+1)}
print(json.dumps(plan,indent=2))
