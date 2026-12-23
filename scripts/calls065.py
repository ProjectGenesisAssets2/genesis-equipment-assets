from pathlib import Path
import json,re
out={}
for ver in ('live053','complete061','complete064'):
 rows=[]
 n=0
 for i in range(10):
  hands=json.loads(Path(f'{ver}-{i}/hands.json').read_text())['hands']
  n+=len(hands)
  for h in hands:
   if not h['decisions']:continue
   d=h['decisions'][-1]
   if d['sent']!='c':continue
   v=d['view']
   prev=0
   for st,hist in enumerate(v['action'].split('/')):
    c=[0,0] if st else [100,50]
    p=int(st==0)
    for m in re.findall('b[0-9]+|[ckf]',hist):
     if m=='c':c[p]=max(c)
     elif m.startswith('b'):c[p]=int(m[1:])
     p=1-p
    paid=prev+c[h['client_pos']]
    cost=max(c)-c[h['client_pos']]
    prev+=min(c)
   if cost+paid==20000:
    assert h['winnings_chips'] in (-20000,0,20000)
    rows.append(dict(batch=i,hand=h['hand'],street=st,cost=cost,actual=h['winnings_chips'],fold=-paid))
 print(ver,n,len(rows),sum(x['actual'] for x in rows),sum(x['fold'] for x in rows),sum(x['fold']-x['actual'] for x in rows))
 out[ver]=dict(n=n,calls=rows)
Path('calls065.json').write_text(json.dumps(out,indent=2))
