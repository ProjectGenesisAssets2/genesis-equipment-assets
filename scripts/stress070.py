from train070 import *
table=json.loads(Path('research/dolly2-070/policy070.json').read_text())
j=int(os.environ['SHARD'])
rows=[]
used=set()
for z,t in enumerate((2,3,6,13,14,15)):
    a=RangeBot(f'stress070-{j}-{t}',weights)
    for h in range(z,1200,6):
        seat=(h//6+j)%2
        i=32000000+j*1200+h
        s=HoldemState.new(1702600000+i,spec)
        a.begin()
        step=0
        stages=set()
        edited=False
        while not s.is_terminal():
            if s.current_player()!=seat:
                oppose(s,i,step,t)
                step+=1
                continue
            m=a.act(s)
            if not edited and s.street not in stages:
                k,opts=choices070(s,m)
                if opts:stages.add(s.street)
                if table.get(k) in opts:
                    edited=True
                    if k not in used:
                        used.add(k)
                        values=[]
                        for move in (m,opts[table[k]]):
                            b=s.clone()
                            b.apply_action(move)
                            scores=[]
                            for r in range(64):
                                profile=(0,1,3,5,6,13,14,15)[r%8]
                                scores.append(continuation(b.clone(),copy.deepcopy(a),33000000+(i-32000000)*64+r,profile,seat,step))
                            values.append(sum(scores)/64)
                        rows.append([k,i,values[1]-values[0]])
            s.apply_action(m)
        a.finish(s.returns()[seat]/spec.big_blind)
Path('stress070.json').write_text(json.dumps(rows))
