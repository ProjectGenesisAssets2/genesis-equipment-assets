import json,glob,statistics as st,collections
blocks=[json.load(open(f)) for f in sorted(glob.glob('test052-*/test052.json'))]
assert len(blocks)==16
rows=sum(blocks,[])
assert len(rows)==len(set(tuple(x[:3]) for x in rows))==64000
assert min(x[0] for x in rows)==5300000 and max(x[0] for x in rows)==5307999
out={}
for t in (2,3,4,6,'all'):
 bs=[[r for r in b if t=='all' or r[1]==t] for b in blocks]
 a=sum(bs,[])
 vals=[sum(r[4]-r[3] for r in b)*100/len(b) for b in bs]
 m=st.mean(vals);e=2.13145*st.stdev(vals)/4
 out[t]=dict(n=len(a),net047=sum(r[3] for r in a),net052=sum(r[4] for r in a),delta_bb100=m,ci95=[m-e,m+e],blocks_won=sum(v>0 for v in vals),edits=collections.Counter(r[5] for r in a if r[5]),clipped_delta=sum(max(-20,min(20,r[4]))-max(-20,min(20,r[3])) for r in a)*100/len(a))
 print(t,out[t])
json.dump(out,open('report052.json','w'),indent=2)
