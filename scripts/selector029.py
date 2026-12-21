"""Select a frozen mode using only previous eligible outcomes, in big blinds."""
import bisect,json,math
from pathlib import Path
profiles=json.loads((Path(__file__).resolve().parents[1]/'research/dolly2-029/profiles.json').read_text())
class Selector:
    def __init__(self,checkpoint=None):
        self.p,self.n=(0.5,0) if checkpoint is None else (checkpoint['p'],checkpoint['n'])
        if not 0<=self.p<=1 or type(self.n)!=int or self.n<0:raise ValueError('Invalid memory')
    def checkpoint(self):
        return dict(p=self.p,n=self.n)
    def choose(self,u):
        m=profiles['means']
        return int((1-self.p)*(m[0][1]-m[0][0])+self.p*(m[1][1]-m[1][0])>0)
    def update(self,a,r):
        if a not in (0,1) or not -200<=r<=200:raise ValueError('Invalid observation')
        b=bisect.bisect_right(profiles['cuts'],r)
        def likelihood(s):
            h=profiles['hist'][s][a]
            return (h[b]+1)/(sum(h)+len(h))
        w=self.p*likelihood(1)
        posterior=w/(w+(1-self.p)*likelihood(0))
        self.p=.005+.99*posterior
        self.n+=1
