from pathlib import Path
import statistics as st,json,collections
blocks=[json.loads(Path(f'verify063-{j}/verify063.json').read_text()) for j in range(16)]
assert all(len(b)==6000 for b in blocks)
assert len({i for b in blocks for i,*_ in b if 10300000<=i<10396000})==96000
out={}
for t in [13,14,3,6,40,'target','all']:
 bs=[[r for r in b if t=='all' or r[1]==t or (t=='target' and r[1] in (13,14))] for b in blocks]
 a=sum(bs,[])
 assert all(r[2]==0 for r in a if r[1] in (13,14))
 g=out[t]=dict(n=len(a),net_bb=[sum(r[i] for r in a) for i in (3,4)],bb100=[100*st.mean(r[i] for r in a) for i in (3,4)],edits=collections.Counter(r[-1] for r in a if r[-1]))
 for limit in (200,20):
  clip=lambda x:max(-limit,min(limit,x))
  delta=[100*st.mean(clip(r[4])-clip(r[3]) for r in b) for b in bs]
  m=st.mean(delta);e=2.13145*st.stdev(delta)/4
  g[str(limit)]=[round(m,3),round(m-e,3),round(m+e,3),sum(v>0 for v in delta)]
 print(t,g)
Path('validation063.json').write_text(json.dumps(out,indent=2))

