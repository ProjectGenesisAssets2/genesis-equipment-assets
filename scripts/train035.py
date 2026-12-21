from table035_game import game_for
from multi035 import Multi
from dolly2_table_learning import RelativeLearner
from dolly2_math_core import equity_features
import os,random,json,numpy as np,math,statistics,collections
from pathlib import Path
n=int(os.environ['N'])
g=game_for(n)
old=RelativeLearner();model=Multi(n)
samples=collections.defaultdict(list)
def inputs(s,p,f):
    x=s.observation_tensor(p)
    assert len(x)==n+104+n
    return (tuple(i for i,x1 in enumerate(x[n:n+52]) if x1),tuple(i for i,x1 in enumerate(x[n+52:n+104]) if x1),p,
        frozenset(f),tuple(map(int,x[n+104:])),tuple(s.legal_actions()))
def rival(s,p,f,i,j,profile):
    r=random.Random(f'035/{n}/{i}/opp/{p}/{j}')
    legal=s.legal_actions()
    if profile==0:return 1 if r.random()<.55 else r.choice(legal)
    h,b,_,_,c,_=inputs(s,p,f)
    live=n-1-len(f)
    q=float(equity_features(h,b,live,32)[0])
    pay=max(c)-c[p]
    u=r.random()
    if pay and q<pay/(sum(c)+pay)+(.06 if profile==2 else -.04) and u>.14:return 0
    if 2 in legal and (q*(live+1)>1.5 or u<(.15 if profile==2 else .04)):return 2
    return 1
def deal(i,mode,profile):
    deck=random.Random(f'035/{n}/{i}/deck')
    own=random.Random(f'035/{n}/{i}/own')
    hero=i%n
    trace=[];calls=collections.Counter();decisions=0
    def rollout(s,f,calls,deck,branch=False):
        nonlocal decisions
        while not s.is_terminal():
            if s.is_chance_node():s.apply_action(deck.choice(s.legal_actions()));continue
            p=s.current_player()
            assert p not in f
            legal=s.legal_actions()
            if p!=hero:
                a=rival(s,p,f,i,calls[p],profile);calls[p]+=1
            elif mode=='call':a=1
            elif mode in ('old','oldtrain'):
                key=old.observe(s.information_state_tensor(p),n,f,p,legal)
                a=old.choose(key,own,mode=='oldtrain');trace.append((key,a))
            else:
                args=inputs(s,p,f)
                if mode=='test':
                    a=model.decide(*args);decisions+=1
                else:
                    key,default,scale,sunk=model.inputs(*args)
                    a=default
                    if not branch:
                        values={}
                        for move in legal:
                            if move==0:values[move]=-sunk
                            else:
                                copydeck=random.Random(0);copydeck.setstate(deck.getstate())
                                values[move]=rollout(s.child(move),f.copy(),calls.copy(),copydeck,True)
                        for move,v in values.items():
                            # Compare to check/call under matched cards, with capped influence in training only.
                            samples[key,move].append(max(-4,min(4,(v-values[1])/scale)))
            assert a in legal
            if a==0:f.add(p)
            s.apply_action(a)
        ret=s.returns()
        assert abs(sum(ret))<1e-5 and min(ret)>=-400 and max(ret)<=400*(n-1)
        return ret[hero]
    v=rollout(g.new_initial_state(),set(),calls,deck)
    if mode=='oldtrain':old.learn(trace,v)
    return v/2,decisions
for i in range(6000):
    deal(i,'oldtrain',i%2 if n%2 else (i//n)%2)
    deal(i,'fit',i%2 if n%2 else (i//n)%2)
scores={}
for (key,a),values in samples.items():
    if len(values)<35:continue
    lo=statistics.mean(values)-statistics.stdev(values)/math.sqrt(len(values))
    if lo>0:scores.setdefault(key,[]).append((lo,a))
model.rows={k:[a for _,a in sorted(seq,reverse=True)]+[1] for k,seq in scores.items()}
export=model.export()
Path('table.json').write_text(json.dumps(export))
model=Multi(n,json.loads(Path('table.json').read_text())['rows'])
old=RelativeLearner.restore(json.loads(json.dumps(old.export())))
rows=[]
for profile in (0,1,2):
    for i in range(10000+profile*2000,12000+profile*2000):
        x=deal(i,'old',profile)[0]
        y,d=deal(i,'test',profile)
        z=deal(i,'call',profile)[0]
        rows.append([i,profile,x,y,z,d])
assert export==model.export()
Path('pairs.json').write_text(json.dumps(rows))
print(n,len(model.rows),len(samples),np.array(rows)[:,2:].sum(0))
