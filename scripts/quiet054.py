from test054 import Defense,Base,river,HoldemState,spec,P,os,json,opening,Action,play
j=int(os.environ['SHARD'])
rows=[]
for t,rate in [(0,.03),(1,.25),(2,.50)]:
    name=f'quiet054-{j}-{t}'
    a=Base(name,river)
    b=Defense(name)
    for h in range(500):
        i=5900000+500*j+h
        initial=HoldemState.new(1702600000+i,spec)
        row=[i,t,rate]
        for bot in (a,b):
            s=initial.clone()
            bot.begin()
            s.apply_action(bot.act(s))
            opening(s,i,t,rate)
            step=1
            # Quiet control checks the flop only in an unraised pot.
            if not s.is_terminal() and s.street==1 and s.current_player()==0 and max(s._contributions)==2:
                s.apply_action(Action('call'))
                step+=1
            v=play(s,bot,i,t,1,step)[0]
            bot.finish(v)
            row.append(v)
        rows.append(row+[b.tag,b.context])
P('quiet054.json').write_text(json.dumps(rows))
