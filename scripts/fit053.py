"""Fit on training shards only. Shards group all responses to a deal."""
from collections import defaultdict,Counter
import statistics as st,json,pathlib
P=pathlib.Path
groups=defaultdict(list)
ids=set()
for j in range(16):
 for i,t,key,alts,v in json.loads(P(f'train053-{j}/train053.json').read_text()):
  assert i not in ids and 5400000+j*3000<=i<5400000+(j+1)*3000
  ids.add(i)
  for name,(u,reply) in alts.items():
   groups[key,name].append((j,t,u-v,max(-20,min(20,u))-max(-20,min(20,v)),reply))
rules={};scores={};report={}
for (key,name),rows in sorted(groups.items()):
 if len(rows)<100:continue
 means=[st.mean(r[2] for r in rows if r[1]==t) for t in (0,1,5) if sum(r[1]==t for r in rows)>=20]
 if len(means)<2:continue
 def bound(k):
  m=st.mean(r[k] for r in rows)
  se=sum(sum(r[k]-m for r in rows if r[0]==j)**2 for j in range(16))**.5*(16/15)**.5/len(rows)
  return m,m-2.2*se
 raw,lower=bound(2)
 clipped,robust=bound(3)
 report[key+'/'+name]=[len(rows),raw,lower,clipped,robust,means,Counter(r[4] or 'terminal' for r in rows)]
 if min(means)>0 and robust>0 and lower>scores.get(key,0):
  scores[key]=lower;rules[key]=name
print(len(ids),len(groups),len(rules))
for k,v in rules.items():print(k,v,report[k+'/'+v][:3])
P('policy053.json').write_text(json.dumps(rules,sort_keys=True,indent=2))
P('training053.json').write_text(json.dumps(dict(eligible=len(ids),groups=report),indent=2))
