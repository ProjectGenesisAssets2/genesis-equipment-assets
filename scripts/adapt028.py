import learn026 as game
from learn026 import P,seed,run,load_agent,hashlib,json,os,sys,np
from scipy.stats import t

class Learner:
    """Bandit over frozen modes. Only sees its selected terminal payoff on eligible hands."""
    def __init__(self):
        self.count=[0,0]
        self.net=[0.,0.]
    def choose(self,u):
        if min(self.count)<40:
            return int(self.count[0]>self.count[1])
        if u%10==0:return (u//10)%2
        return int(self.net[1]/self.count[1]>self.net[0]/self.count[0])
    def update(self,a,r):
        self.count[a]+=1
        self.net[a]+=r

def train(j):
    path=P('reference/artifacts/deployment/holdem-ppo.pt').resolve()
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='d3165605cd875bdee83413221cc180b80abf6bf042d799b214442de96b605377'
    game.bot=load_agent(str(path))
    model=json.loads(P('research/dolly2-026/policy.json').read_text())
    log=[]
    for style in (3,4):
        agent=Learner()
        for h in range(3000):
            i=100000+3000*j+h
            seat=h%2
            arm=agent.choose(seed('explore',i))
            k,v=run(i,seat,style,model if arm else {},None)
            if k:
                agent.update(arm,v)
                k2,c=run(i,seat,style,{} if arm else model,None)
                assert k2==k
            else:c=v
            base,new=(c,v) if arm else (v,c)
            log.append([i,style,k,arm,v,base,new])
        print(j,style,agent.count,agent.net)
    P('online.json').write_text(json.dumps(log))

def stats(z):
    z=np.array(z)
    m=z.mean()
    e=t.ppf(.975,len(z)-1)*z.std(ddof=1)/np.sqrt(len(z))
    return [m,m-e,m+e]
def report():
    out={}
    rows=[json.loads(P(f'data/session-{j}/online.json').read_text()) for j in range(12)]
    for style in (3,4):
        groups=[[r for r in block if r[1]==style] for block in rows]
        assert all(len(g)==3000 for g in groups)
        totals=np.array([[r[4:] for r in g] for g in groups]).sum(1)
        out[style]=dict(net_online_023_026=totals.sum(0).tolist(),delta_vs_023=stats((totals[:,0]-totals[:,1])/30),
            delta_vs_026=stats((totals[:,0]-totals[:,2])/30),
            late_fraction_026=float(np.mean([r[3] for g in groups for r in g[-1000:] if r[2]])))
    print(out)
    P('summary.json').write_text(json.dumps(out,indent=2))
    P('sessions.json').write_text(json.dumps(rows))

if __name__=='__main__':
    if sys.argv[1]=='report':report()
    else:train(int(os.environ['SHARD']))
