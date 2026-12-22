from learn043 import game, Base, Session as Previous, P,json,sys,os,hashlib,load_agent,HoldemState,spec,adversary,np,copy,stats,collect
from session045 import Session,opening,bucket,response,Action,strength
from learn026 import seed,menu,action_for_slot
from collections import defaultdict
model=json.loads(P('research/dolly2-043/policy.json').read_text())

def rival(s,i,j,t):
    if t<5:return adversary(s,i,j,t)
    # Independent pressure profiles. 5 used for training and 6 held out.
    q=strength(s,96)
    c=s._contributions;cost=max(c)-c[s.current_player()]
    odds=cost/(sum(c)+cost)
    u=seed('pressure045',i,j)/2**32
    l=menu(s)
    if not j and not s.street and s.current_player()==0:
        if not cost:
            if q>.57 or u<(.20 if t==5 else .36):return s.apply_action(Action('raise_to',6))
        elif cost<=4:
            if q>.68 or u<(.08 if t==5 else .15):return s.apply_action(Action('raise_to',max(c)*3))
            if q<(.38 if t==5 else .34):return s.apply_action(Action('fold'))
        else:return adversary(s,i,j,1)
        return s.apply_action(Action('call'))
    if cost and q<max(odds+.08,.32+.055*s.street):a=0
    elif 2 in l and (q>.77 or (cost==0 and u<(.28 if t==5 else .41))):a=2
    else:a=1
    s.apply_action(action_for_slot(s,a))

def play(s,a,i,t,seat,start=0):
    step=start;defense=None
    while not s.is_terminal():
        if s.current_player()==seat:
            m=a.act(s)
            if not s.street and seat==1 and len(s.history)==2 and m.kind=='call' and max(s._contributions)>s._contributions[1]:
                defense=[response(s),-s._contributions[1]/2]
            s.apply_action(m)
        else:
            rival(s,i,step,t);step+=1
    assert sum(s.returns())==0
    return s.returns()[seat]/2,defense

def train(j):
    rows=[]
    for t in range(6):
        bot=Previous(f'train045-{j}-{t}',model,44)
        for h in range(400):
            i=4100000+2400*j+t*400+h
            s=HoldemState.new(1702600000+i,spec)
            bot.begin();move=bot.act(s)
            if move.kind!='call':
                s.apply_action(move)
                bot.finish(play(s,bot,i,t,1)[0])
                continue
            k=bucket(s);actions={'fold':[-.5,None]}
            for name in ['4','5','limp']:
                b=s.clone()
                a=copy.deepcopy(bot) if name!='limp' else bot
                b.apply_action(opening(b,name))
                actions[name]=play(b,a,i,t,1)
            bot.finish(actions['limp'][0])
            rows.append([i,t,k,actions])
    return rows

def fit():
    blocks=collect('train')
    plan={'open':{},'defend':{}}
    info={}
    def assess(data):
        x=np.array(data);m=x.mean();e=x.std(ddof=1)/np.sqrt(len(x))
        return [len(x),float(m),float(e)]
    # Disjoint data for selecting the opening and estimating defense.
    first=defaultdict(list);second=defaultdict(list)
    for batch in blocks[:10]:
        for i,t,k,actions in batch:
            for a in ['4','5','fold']:
                first[k,a].append(actions[a][0]-actions['limp'][0])
    scores={}
    for (k,a),data in sorted(first.items()):
        n,m,e=assess(data);info[k+'_'+a]=[n,m,e]
        if n>=150 and m-2*e>scores.get(k,0):
            scores[k]=m-2*e;plan['open'][k]=a
    for batch in blocks[10:]:
        for i,t,k,actions in batch:
            a=plan['open'].get(k,'limp')
            v,d=actions[a]
            if d:second['/'.join((k,a,d[0]))].append(d[1]-v)
    for key,data in sorted(second.items()):
        if len(data)<2:continue
        n,m,e=assess(data);info[key]=[n,m,e]
        if n>=60 and m-1.96*e>0:plan['defend'][key]=n
    P('policy.json').write_text(json.dumps(plan,indent=2))
    P('training.json').write_text(json.dumps(dict(groups=info,eligible=sum(map(len,blocks))),indent=2))
    print(plan)

def test(j):
    plan=json.loads(P('policy.json').read_text());rows=[]
    for t in range(7):
        name=f'test045-{j}-{t}'
        bots=[Previous(name,model,44),Session(name,model,45,plan),Session(name,model,46,plan)]
        for h in range(500):
            i=4300000+3500*j+t*500+h
            s=HoldemState.new(1702600000+i,spec)
            seat=h%2;row=[i,t,seat]
            for a in bots:
                a.begin();v,_=play(s.clone(),a,i,t,seat);a.finish(v)
                row.append(v)
            row.extend([bots[1].openEdit,bots[2].openEdit,bots[2].defEdit])
            rows.append(row)
    return rows

def report():
    x=np.array(collect('test'));assert x.shape==(16,3500,9)
    out={}
    for t in range(8):
        y=x if t==7 else np.array([z[z[:,1]==t] for z in x])
        v=y[:,:,3:6]
        out[t]=dict(net=v.sum((0,1)).tolist(),edits=y[:,:,6:].sum((0,1)).tolist(),
            sb=v[:,1::2].sum((0,1)).tolist(),busts=(v==-200).sum((0,1)).tolist(),
            delta={str(a)+'-'+str(b):stats((v[:,:,a]-v[:,:,b]).mean(1)*100) for a,b in [(1,0),(2,0),(2,1)]})
    print(out)
    P('summary.json').write_text(json.dumps(out))
    P('all.json').write_text(json.dumps(x.tolist()))
if __name__=='__main__':
    stage=sys.argv[1]
    if stage=='fit':fit()
    elif stage=='report':report()
    else:
        path=P('reference/artifacts/deployment/holdem-ppo.pt').resolve()
        assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
        game.bot=load_agent(str(path))
        rows=(train if stage=='train' else test)(int(os.environ['SHARD']))
        P('rows.json').write_text(json.dumps(rows))
