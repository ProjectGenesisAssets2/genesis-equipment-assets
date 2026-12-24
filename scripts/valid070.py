from train070 import *
table=json.loads(Path('research/dolly2-069/policy069.json').read_text())
table70=json.loads(Path('research/dolly2-070/policy070.json').read_text())
j=int(os.environ['SHARD'])
rows=[]
for z,t in enumerate((2,3,6,13,14,15,40)):
    name=f'valid070-{j}-{t}'
    agents=[RangeBot(name,weights),Attack(name,table),Attack(name,{k:v for k,v in table.items() if k.startswith('1.')}),Attack(name,{k:v for k,v in table.items() if k.startswith('2.')}),Plan070(name,table70)]
    controls=[RC() if t==40 else None for _ in agents]
    same=[True]*5
    for h in (range(2500,3000) if t==40 else range(z,2500,6)):
        seat=(h+j)%2 if t==40 else (h//6+j)%2
        i=31000000+j*3000+h
        initial=HoldemState.new(1702600000+i,spec)
        row=[i,t,seat]
        for idx,(a,b) in enumerate(zip(agents,controls)):
            s=initial.clone()
            a.begin()
            if b:b.table.begin(1-seat,[spec.stack]*2,spec.big_blind)
            step=0
            jam=False
            turn_paid=None
            while not s.is_terminal():
                if s.street==3 and turn_paid is None:turn_paid=s._street_start[seat]/spec.big_blind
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
            edit=getattr(a,'edit070',None) or getattr(a,'edit069',None)
            if edit:same[idx]=False
            if idx and same[idx]:assert [v,jam,turn_paid]==row[3][:3]
            row.append([v,jam,turn_paid,edit])
        rows.append(row)
assert len(rows)==3000
Path('valid070.json').write_text(json.dumps(rows))
