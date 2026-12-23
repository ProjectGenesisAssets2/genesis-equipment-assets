from pathlib import Path
import statistics as st,json,collections
blocks=[json.loads(Path(f'test061-{j}/test061.json').read_text()) for j in range(16)]
assert all(len(b)==4000 for b in blocks)
assert len({i for b in blocks for i,*_ in b if 8900000<=i<8964000})==64000
out={}
for t in [2,3,4,6,40,'all']:
 bs=[[r for r in b if t=='all' or r[1]==t] for b in blocks]
 a=sum(bs,[])
 assert sum(r[2] for r in a)*2==len(a)
 g=out[t]=dict(n=len(a),net_bb=[sum(r[i] for r in a) for i in (3,5)],bb100=[100*st.mean(r[i] for r in a) for i in (3,5)],jams=[sum(r[i] for r in a) for i in (4,6)],edits=collections.Counter(r[-1] for r in a if r[-1]))
 for limit in (200,20):
  clip=lambda x:max(-limit,min(limit,x))
  delta=[100*st.mean(clip(r[5])-clip(r[3]) for r in b) for b in bs]
  m=st.mean(delta);e=2.13145*st.stdev(delta)/4
  g[str(limit)]=[round(m,3),round(m-e,3),round(m+e,3),sum(v>0 for v in delta)]
 print(t,g)
Path('report061.json').write_text(json.dumps(out,indent=2))
