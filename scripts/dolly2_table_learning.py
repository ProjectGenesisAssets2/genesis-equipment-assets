"""Online Monte Carlo learner for simulated equal-stack FCPA tables."""
import math, random
import numpy as np
from dolly2_math_core import equity_features

class TableLearner:
    def __init__(self):
        self.memory={}
    def observe(self, tensor, n, folded, seat, legal):
        assert 2<=n<=10 and seat not in folded and set(folded)<=set(range(n))
        live=n-1-len(folded)
        assert live>=1
        cards=np.asarray(tensor)[n:n+104]
        hole=tuple(map(int,np.flatnonzero(cards[:52])))
        board=tuple(map(int,np.flatnonzero(cards[52:])))
        q=float(equity_features(hole,board,live,48)[0])
        return (n,live,len(board),min(5,int(q*6)),tuple(sorted(legal)))
    def choose(self,key,rng,training):
        legal=key[-1]
        if training and rng.random()<.20:return rng.choice(legal)
        def score(a):
            count,total=self.memory.get((key,a),(0,0.))
            return total/(count+12)
        return max(legal,key=lambda a:(score(a),a==1,-a))
    def learn(self,trace,net):
        for key,a in trace:
            count,total=self.memory.get((key,a),(0,0.))
            self.memory[key,a]=(count+1,total+net/400)

    def export(self):
        return [[*key,a,count,total] for (key,a),(count,total) in self.memory.items()]
    @classmethod
    def restore(cls,rows):
        policy=cls()
        for n,live,street,bucket,legal,a,count,total in rows:
            policy.memory[(n,live,street,bucket,tuple(legal)),a]=(count,total)
        return policy

class RelativeLearner(TableLearner):
    def observe(self,tensor,n,folded,seat,legal):
        live=n-1-len(folded)
        assert 1<=live<n<=10 and seat not in folded
        cards=np.asarray(tensor)[n:n+104]
        hole=tuple(map(int,np.flatnonzero(cards[:52])))
        board=tuple(map(int,np.flatnonzero(cards[52:])))
        q=float(equity_features(hole,board,live,48)[0])
        bucket=sum(q*(live+1)>=cut for cut in (.5,.8,1.,1.25,1.6))
        return (n,live,len(board),bucket,tuple(sorted(legal)))
