import json,os,pathlib,random,statistics,pyspiel
from dolly2_table_learning import RelativeLearner
def game_for(n):
    return pyspiel.load_game('universal_poker',dict(numPlayers=n,betting='nolimit',
        stack=' '.join(['400']*n),blind='2 1' if n==2 else ' '.join(map(str,[1,2]+[0]*(n-2))),
        numRounds=4,firstPlayer='2 1 1 1' if n==2 else '3 1 1 1',numSuits=4,numRanks=13,
        numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa'))


n=int(os.environ['N'])
game=game_for(n)
model=RelativeLearner()
out=pathlib.Path('tables');out.mkdir()
def hand(i,mode):
    rng=random.Random(f'020/{n}/{i}/deck')
    other=random.Random(f'020/{n}/{i}/rivals')
    own=random.Random(f'020/{n}/{i}/hero')
    hero=i%n
    state=game.new_initial_state()
    folded=set()
    trace=[]
    while not state.is_terminal():
        if state.is_chance_node():
            action=rng.choice(state.legal_actions())
        else:
            seat=state.current_player()
            assert seat not in folded
            legal=state.legal_actions()
            if seat==hero:
                key=model.observe(state.information_state_tensor(seat),n,folded,seat,legal)
                action=1 if mode=='control' else model.choose(key,own,mode=='train')
                trace.append((key,action))
            else:
                action=1 if other.random()<.5 else other.choice(legal)
            if action==0:folded.add(seat)
            assert action in legal
        state.apply_action(action)
    ret=state.returns()
    assert abs(sum(ret))<1e-6
    if mode=='train':model.learn(trace,ret[hero])
    return ret[hero]/2,len(trace),sum(k[1]<n-1 for k,a in trace)
train=[hand(i,'train') for i in range(4000)]
rows=json.dumps(model.export())
model=RelativeLearner.restore(json.loads(rows))
assert json.dumps(model.export())==rows
pathlib.Path('memory.json').write_text(rows)
evals=[(hand(i,'control')[0],hand(i,'test')[0]) for i in range(5000,10000)]
assert json.dumps(model.export())==rows
delta=[b-a for a,b in evals]
mu=statistics.mean(delta)
err=1.96*statistics.stdev(delta)/len(delta)**.5
result=dict(players=n,train=4000,test=5000,decisions=sum(x[1] for x in train),reduced_fields=sum(x[2] for x in train),control=sum(a for a,b in evals),learned=sum(b for a,b in evals),delta_ci=[mu-err,mu+err],restored=True)
(out/'summary.json').write_text(json.dumps(result))
(out/'pairs.json').write_text(json.dumps(evals))
print('TABLE_RESULT '+json.dumps(result))
