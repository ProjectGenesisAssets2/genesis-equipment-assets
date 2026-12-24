"""Sensitivity only. Same private cards within each scenario, 64 paired response draws."""
from train069 import *
import collections
j=int(os.environ['SHARD'])
table=json.loads(Path('research/dolly2-069/policy069.json').read_text())
limit=4
rows=[]
count=collections.Counter()
for z,t in enumerate((0,1,5,10,11,12)):
    a=RangeBot(f'stress069-{j}-{t}',weights)
    for h in range(z,1800,6):
        i=21000000+j*1800+h
        seat=(h//6+j)%2
        s=HoldemState.new(1702600000+i,spec)
        a.begin()
        step=0
        tested=False
        while not s.is_terminal():
            if s.current_player()!=seat:
                oppose(s,i,step,t)
                step+=1
                continue
            m=a.act(s)
            c=context(s)
            old=m.amount+s._street_start[seat] if m.kind=='raise_to' else c.current
            group=None
            if not tested and s.street and c.low is not None and m.kind!='fold':
                if old==c.effective and count['existing']<limit:
                    group='existing'
                    _,opts=options069(s,m)
                elif m.kind=='call' and c.cost and c.effective-c.current<=2*c.pot and count['new']<limit:
                    q=strength(s,512)
                    if q>=.8 and review(c,'raise_to',c.effective,q).target==c.effective:
                        group='new'
                        opts={'jam':Action('raise_to',c.effective-s._street_start[seat])}
                elif count['selected']<limit:
                    k,opts=options069(s,m)
                    if table.get(k) in opts:
                        group='selected'
                        opts={table[k]:opts[table[k]]}
            if group and opts:
                tested=True
                count[group]+=1
                scores={}
                for name,mv in dict(base=m,**opts).items():
                    b=s.clone()
                    b.apply_action(mv)
                    values=[]
                    for r in range(64):
                        profile=(0,1,3,5,6,13,14,15)[r%8]
                        values.append(continuation(b.clone(),copy.deepcopy(a),22000000+100*(i-21000000)+r,profile,seat,step))
                    scores[name]=sum(values)/64
                rows.append([i,group,s.street,scores])
            s.apply_action(m)
        a.finish(s.returns()[seat]/spec.big_blind)
Path('stress069.json').write_text(json.dumps(rows))
