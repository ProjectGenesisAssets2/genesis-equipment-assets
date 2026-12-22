from learn043 import P,json,os,HoldemState,spec
from learn026 import Units,menu,strength,action_for_slot,option,encode_action
from poker_lab.slumbot import state_from_response
from session045 import Session
from learn045 import rival,play,model
from copy import deepcopy
plan=json.loads(P('research/dolly2-045/policy047.json').read_text())
j=int(os.environ['SHARD'])
trace=[]
for view in [{"client_pos":1,"hole_cards":["As","Qs"],"board":[],"action":"b300b900b2700b8100"},{"client_pos":1,"hole_cards":["Ac","9c"],"board":["8d","5s","3c","Ad"],"action":"cb300c/kk/b300"},{"client_pos":1,"hole_cards":["Kd","3d"],"board":["Ad","Kh","7s"],"action":"cb300c/b300"},{"client_pos":1,"hole_cards":["9c","8d"],"board":["As","9d","3c","Jh","8h"],"action":"cb300c/b300c/b1200c/k"},{"client_pos":1,"hole_cards":["Ad","Kd"],"board":["As","3c","2s"],"action":"ck/k"}]:
 s=state_from_response(view)
 slot,key=option(s,1234)
 a=action_for_slot(s,slot)
 alt=action_for_slot(s,2 if 2 in menu(s) and menu(s)[2]<s.spec.stack else 1)
 trace.append([view['hole_cards'],strength(s,512),slot,key,*[encode_action(m,facing_bet=max(s._contributions)>s._contributions[1]) for m in (a,alt)]])
print(trace,flush=True)
rows=[]
for t in (5,6):
 for seat in (0,1):
  bot=Session(f'fork051-{j}-{seat}-{t}',model,47,plan)
  for h in range(500):
   i=5100000+500*j+h
   s=HoldemState.new(1702600000+i,spec)
   bot.begin()
   step=0
   obs=None
   while not s.is_terminal():
    if s.current_player()!=seat:
     rival(s,i,step,t)
     step+=1
     continue
    m=bot.act(s)
    if obs is None and m.kind=='raise_to' and 3 in menu(s) and m==action_for_slot(s,3):
     legal=menu(s)
     obs=[i,t,seat,s.street,strength(s,512),sum(s._contributions)/2,(400-s._contributions[seat])/2]
     for alt in (1,2):
      if alt not in legal:
       obs.append(None)
       continue
      b=s.clone()
      b.apply_action(action_for_slot(b,alt))
      obs.append(play(b,deepcopy(bot),i,t,seat,step)[0])
    s.apply_action(m)
   v=s.returns()[seat]/2
   bot.finish(v)
   if obs is not None:rows.append(obs+[v])
P('fork051.json').write_text(json.dumps(dict(trace=trace,rows=rows)))
