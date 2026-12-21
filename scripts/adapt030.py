from adapt028 import Learner,stats,game,P,seed,run,load_agent,hashlib,json,os,sys,np
from selector029 import Selector as Old
from selector030 import Selector
def train(j):
    path=P('reference/artifacts/deployment/holdem-ppo.pt').resolve()
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
    game.bot=load_agent(str(path))
    table=json.loads(P('research/dolly2-026/policy.json').read_text())
    log=[]
    for scenario in range(4):
        old=Old();new=Selector()
        for h in range(2000):
            i=400000+8000*j+2000*scenario+h
            style=[3,4,3+((sum(h>=cut for cut in (317,782,1119,1625))+j)%2),1][scenario]
            u=seed('explore',i)
            a=old.choose(u)
            k,x=run(i,h%2,style,{},None)
            b=new.choose_key(k)
            if k:
                k2,y=run(i,h%2,style,table,None)
                assert k==k2
                old.update(a,[x,y][a])
            else:y=x
            new.observe(k,b,[x,y][b])
            log.append([i,scenario,style,k,a,b,x,y,new.p])
            if h%250==249:new=Selector(json.loads(json.dumps(new.checkpoint())))
    P('online.json').write_text(json.dumps(log))
def report():
    rows=[json.loads(P(f'data/session-{j}/online.json').read_text()) for j in range(16)]
    out={}
    for s in range(4):
        groups=[[r for r in block if r[1]==s] for block in rows]
        assert all(len(g)==2000 for g in groups)
        vals=np.array([[[r[6],r[7],r[6+r[4]],r[6+r[5]]] for r in g] for g in groups])
        delta=vals[:,:,3]-vals[:,:,2]
        out[s]=dict(net_023_026_029_030=vals.sum((0,1)).tolist(),
          delta_ci=stats(delta.sum(1)/20),early_ci=stats(delta[:,:400].sum(1)/4),
          busts=(vals==-200).sum((0,1)).tolist(),
          improved=int((delta.sum(1)>0).sum()))
    print(out)
    P('summary.json').write_text(json.dumps(out,indent=2))
    P('sessions.json').write_text(json.dumps(rows))
if __name__=='__main__':
    if sys.argv[1]=='report':report()
    else:train(int(os.environ['SHARD']))
