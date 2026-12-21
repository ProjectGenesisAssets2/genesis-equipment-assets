"""All completed hands inform opponent inference. No table IDs or hidden cards."""
import bisect,math,json
from pathlib import Path
from selector029 import Selector as Prior
M=json.loads((Path(__file__).resolve().parents[1]/'research/dolly2-030/profiles.json').read_text())
class Selector(Prior):
    def choose_key(self,k):
        if not k:return 0
        x,y=[m['values'][k] for m in M]
        def mix(name):return (1-self.p)*x[name]+self.p*y[name]
        # Prefer lower risk only if EV gap is within one estimated standard error.
        se=math.hypot((1-self.p)*x['se'],self.p*y['se'])
        if abs(mix('diff'))<=se and abs(mix('risk'))>=.02:
            return int(mix('risk')<0)
        return int(mix('diff')>0)
    def observe(self,k,a,r):
        if not -200<=r<=200:raise ValueError('Invalid return')
        if k:
            idx=bisect.bisect_right([-199,-20,0,5,20,199],r)
            hist=[m['values'][k]['payout'][a] for m in M]
        else:
            bins=(-4,-3,-2,-1,.5,1,2,3,4)
            idx=bins.index(r) if r in bins else 9
            hist=[m['hist'] for m in M]
        l=[(h[idx]+1)/(sum(h)+len(h)) for h in hist]
        odds=max(.125,min(8,l[1]/l[0]))
        self.p=.005+.99*self.p*odds/(1-self.p+self.p*odds)
        self.n+=1
