import json,glob,statistics as st,collections
blocks=[json.load(open(f)) for f in sorted(glob.glob('test053-*/test053.json'))]
assert len(blocks)==16
rows=sum(blocks,[])
assert len(rows)==len(set(tuple(x[:3]) for x in rows))==64000
assert min(x[0] for x in rows)==5500000 and max(x[0] for x in rows)==5507999
out={}
for t in (2,3,4,6,'all'):
 bs=[[r for r in b if t=='all' or r[1]==t] for b in blocks]
 a=sum(bs,[])
 g=out[t]=dict(n=len(a),net_bb=[sum(x[i] for x in a) for i in range(3,7)],river_edits=sum(bool(r[7]) for r in a))
 for i,j,label in [(4,3,'river'),(5,3,'flop'),(6,3,'combined'),(6,5,'increment')]:
  for cap in [200,20]:
   clip=lambda x:max(-cap,min(cap,x))
   vals=[sum(clip(r[i])-clip(r[j]) for r in b)*100/len(b) for b in bs]
   m=st.mean(vals);e=2.13145*st.stdev(vals)/4
   g[label+str(cap)]=[round(v,3) for v in [m,m-e,m+e]]+[sum(v>0 for v in vals)]
 print(t,g)
json.dump(out,open('report053.json','w'),indent=2)
