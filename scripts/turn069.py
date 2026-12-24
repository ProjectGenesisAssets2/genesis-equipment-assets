from train069 import *
table=json.loads(Path('research/dolly2-069/policy069.json').read_text())
table={'2.raise.2':table['2.raise.2']}
j=int(os.environ['SHARD'])
rows=[]
for z,t in enumerate((2,3,6,13,14,15,40)):
    name=f'turn069-{j}-{t}'
    agents=[RangeBot(name,weights),Attack(name,table)]
    controls=[RC(),RC()] if t==40 else [None,None]
    same=True
    for h in (range(5000,6000) if t==40 else range(z,5000,6)):
        seat=(h+j)%2 if t==40 else (h//6+j)%2
        i=26000000+j*6000+h
        initial=HoldemState.new(1702600000+i,spec)
        row=[i,t,seat]
        for a,b in zip(agents,controls):
            s=initial.clone()
            a.begin()
            if b:b.table.begin(1-seat,[spec.stack]*2,spec.big_blind)
            step=0
            jam=False
            while not s.is_terminal():
                if s.current_player()==seat:
                    m=a.act(s)
                    if m.kind=='raise_to':
                        c=context(s)
                        to=m.amount+s._street_start[seat]
                        assert c.low<=to<=min(c.high,c.effective)
                        if to==c.effective:
                            jam=True
                            assert to-c.current<=c.pot or strength(s,512)>=.8
                    s.apply_action(m)
                else:
                    if b:s.apply_action(b.act(s))
                    else:oppose(s,i,step,t)
                    step+=1
            assert sum(s.returns())==0
            v=s.returns()[seat]/spec.big_blind
            a.finish(v)
            if b:b.table.finish(-v*spec.big_blind)
            row.extend([v,jam])
        row.append(agents[1].edit069)
        if row[-1]:same=False
        if same:assert row[3:5]==row[5:7]
        rows.append(row)
assert len(rows)==6000
Path('turn069.json').write_text(json.dumps(rows))
