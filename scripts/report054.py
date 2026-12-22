import glob,json,statistics as st
from pathlib import Path
blocks=[json.load(open(f)) for f in sorted(glob.glob('test054-*/test054.json'))]
assert len(blocks)==16 and all(len(b)==2500 for b in blocks)
rows=sum(blocks,[])
assert len(set(tuple(r[:3]) for r in rows))==40000
out={}
for t,rate in [(2,.07),(2,.32),(2,.65),(3,None),(6,None),(0,None)]:
 b=[[r for r in g if not t or r[1:3]==[t,rate]] for g in blocks]
 a=sum(b,[])
 vals=[100*sum(r[4]-r[3] for r in g)/len(g) for g in b]
 m=st.mean(vals);e=2.13145*st.stdev(vals)/4
 g=out[str((t,rate))]=dict(n=len(a),bb053=sum(r[3] for r in a),bb054=sum(r[4] for r in a),delta=m,ci95=[m-e,m+e],better=sum(x>0 for x in vals))
 for label in ['fold','defend']:
  x=[r for r in a if r[5]==label]
  g[label]=[len(x),sum(r[4]-r[3] for r in x),sum(r[4]>r[3] for r in x)]
 print(t,rate,g)
Path('report054.json').write_text(json.dumps(out,indent=2))
