import glob,json,statistics as st
from pathlib import Path
blocks=[json.load(open(f)) for f in sorted(glob.glob('quiet054-*/quiet054.json'))]
assert len(blocks)==16 and all(len(b)==1500 for b in blocks)
rows=sum(blocks,[])
assert len(set(tuple(r[:3]) for r in rows))==24000
out={}
for t,rate in [(0,.03),(1,.25),(2,.50),(None,None)]:
 b=[[r for r in g if t is None or r[1:3]==[t,rate]] for g in blocks]
 a=sum(b,[])
 vals=[100*sum(r[4]-r[3] for r in g)/len(g) for g in b]
 m=st.mean(vals);e=2.13145*st.stdev(vals)/4
 g=out[str((t,rate))]=dict(n=len(a),bb053=sum(r[3] for r in a),bb054=sum(r[4] for r in a),delta=m,ci95=[m-e,m+e],better=sum(x>0 for x in vals))
 for label in ['fold','defend']:
  x=[r for r in a if r[5]==label]
  g[label]=[len(x),sum(r[4]-r[3] for r in x),sum(r[4]>r[3] for r in x)]
 print(t,rate,g)
Path('quiet_report054.json').write_text(json.dumps(out,indent=2))
