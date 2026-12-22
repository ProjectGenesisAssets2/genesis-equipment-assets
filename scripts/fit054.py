import json,glob,statistics as st,collections
from pathlib import Path
bands={};data=collections.defaultdict(list)
for j in range(16):
 d=json.load(open(f'train054-{j}/train054.json'))
 bands.update(d['bands'])
 for i,t,k,w,v in d['rows']:
  assert 5600000+4500*j<=i<5600000+4500*(j+1)
  data[k].append((j,t,w,v))
assert len(bands)==1326
def bucket(cards):
 a,b=cards
 return bands.get(a+b,bands.get(b+a))
def history(pat):
 for p in sorted(glob.glob(pat+'-*/hands.json')):
  for h in json.load(open(p))['hands']:
   if h['client_pos']==1 and h['action'].startswith('cb300c'):
    yield p,bucket(h['decisions'][0]['view']['hole_cards']),h['winnings_chips']
print(sum(map(len,data.values())))
rules={}
for k,x in sorted(data.items()):
 base=k.split('.')[-1]
 def assess(a):
  ds=[v[a]-v[base] for j,t,w,v in x]
  m=st.mean(ds)
  se=sum(sum(d-m for d,(j,t,w,v) in zip(ds,x) if j==l)**2 for l in range(16))**.5*(16/15)**.5/len(x)
  return m-2.13*se
 best=max(('fold','call','raise'),key=assess)
 if len(x)>=150 and assess(best)>0:rules[k]=best
 print(k,len(x),round(st.mean(w for j,t,w,v in x),2),*[round(st.mean(v[a] for j,t,w,v in x),2) for a in ('call','raise')],rules.get(k,'-'))
for p in ['*044','*047']:
 h=list(history(p))
 print(p,[(k,len(b),sum(b),sum(max(-2000,min(2000,v)) for v in b)) for k in range(7) if (b:=[v for _,q,v in h if q==k])])

quiet=[]
for k in range(2,6):
 groups=[[v for _,q,v in history(p) if q==k] for p in ('*044','*047')]
 vals=sum(groups,[])
 if not all(len(v)>=30 and st.mean(v)<-100 for v in groups):break
 if st.mean(max(-2000,min(2000,v)) for v in vals)>=-100:break
 quiet.append(k)
# Reopen only adjacent to the original cutoff against frequent raises.
policy={'fold_bands':quiet,'active':{k:v for k,v in rules.items() if k=='2.1.fold' and v=='call'}}
Path('policy054.json').write_text(json.dumps(policy,indent=2))
