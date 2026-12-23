import json,re
from pathlib import Path
out=[]
for i in range(10):
 for h in json.loads(Path(f'complete064-{i}/hands.json').read_text())['hands']:
  v=h['winnings_chips']
  if abs(v)!=20000:continue
  seat=h['client_pos']
  a=[]
  for d in h['decisions']:
   view=d['view']
   prev=0
   for st,hist in enumerate(view['action'].split('/')):
    c=[0,0] if st else [100,50]
    p=int(st==0)
    for m in re.findall('b[0-9]+|[ckf]',hist):
     if m=='c':c[p]=max(c)
     if m.startswith('b'):c[p]=int(m[1:])
     p=1-p
    paid=prev+c[seat]
    cost=max(c)-c[seat]
    prev+=min(c)
   if cost:a.append([st,d['sent'],cost,-paid,-paid-v])
  out.append(dict(batch=i,hand=h['hand'],cards=view['hole_cards'],board=view['board'],actual=v,alternatives=a))
  print(view['hole_cards'],v,a)
Path('pots065.json').write_text(json.dumps(out,indent=2))
