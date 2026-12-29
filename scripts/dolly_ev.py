"""One public observation encoder and one shared policy, for 2..10 seats."""
import math
from dolly076 import Dolly076
from dolly2_math_core import equity_features

def options(p, stacks, c, folded, targets, minimum):
    menu = dict(targets)
    # Extra size between the passive and pot-sized actions when available.
    if minimum is not None:
        half = max(c) + (sum(c) + max(c) - c[p]) // 2
        if minimum <= half < min(stacks[p], max(stacks[i] for i in range(len(c))
                                               if i != p and i not in folded)):
            if half not in menu.values():
                menu[4] = half
    return menu

def encode(a, h, b, f, c, hist, events, base):
    p, st, bb = a.seat, len(b), a.bb
    rivals = [i for i in range(a.n) if i != p and i not in f]
    k = len(rivals)
    cap = min(a.stacks[p], max(a.stacks[i] for i in rivals))
    current = min(a.stacks[p], max(c))
    cost = current - c[p]
    pool = sum(min(x, current) for x in c) + cost
    odds = cost / pool
    q, se, cat, hi, lo, pair, suited, gap, _, _, paired, flush = map(
        float, equity_features(tuple(h), tuple(b), k, 384))
    fast = float(equity_features(tuple(h), tuple(b), k, 96)[0])
    heads = float(equity_features(tuple(h), tuple(b), 1, 192)[0])
    raises = [e for e in events if e[2] >= 2 and e[0] != p]
    last = raises[-1] if raises else None
    def ag(i):
        rows = a.memo.get(a.ids[i], ())
        return (2 + sum(row[1] for row in rows)) / (8 + len(rows))
    active = [i for i in rivals if c[i] < a.stacks[i]]
    return [base, st, a.n, k, len(active), q, se, fast, heads, q*(k+1),
            q-odds, odds, math.log1p(pool/bb), cost/bb, c[p]/bb,
            max(0, cap-current)/pool, cost/(a.stacks[p]-c[p]), cap/bb,
            cat, hi, lo, pair, suited, gap, paired, flush,
            len(raises), sum(e[1]==st for e in raises),
            last[5]/last[4] if last else 0, ag(last[0]) if last else 0,
            sum(ag(i) for i in rivals)/k,
            sum(c[i]<current and a.stacks[i]>c[i] for i in rivals),
            int(p==1 if a.n==2 else p==a.n-1),
            sum(i not in f and i!=p and not any(u==a.ids[i] and s==st for u,s,_ in hist)
                for i in active)]

import json
import statistics
from pathlib import Path
from functools import lru_cache

def predict(head, x):
    intercept, trees = head
    y = intercept
    for tree in trees:
        node = tree[0]
        while len(node)>1:
            feature, cut, left, right = node
            node = tree[left if x[feature]<=cut else right]
        y += node[0]
    return y

def scores(model, x, menu):
    base=x[0]
    out={base:(0.,0.)}
    for m in menu:
        if m==base:continue
        preds=[predict(head,x) for head in model['heads'][str(m)]]
        out[m]=(statistics.mean(preds),statistics.stdev(preds))
    return out

def choose(values,penalty):
    return max(values,key=lambda m:values[m][0]-penalty*values[m][1])

@lru_cache(maxsize=1)
def weights():
    return json.loads(Path('ev-model.json').read_text())

class DollyEV(Dolly076):
    """Conservative rollout policy improvement, one departure per hand."""
    predict_ev=True
    parameters=staticmethod(weights)
    def start(self,*args):
        super().start(*args)
        self.risk=[]
        self.deviated=False

    def reviewed(self,h,b,f,c,targets,hist,minimum=None,public_events=()):
        base=super().action(h,b,f,c,list(targets),hist)
        m=base
        menu=options(self.seat,self.stacks,c,f,targets,minimum)
        if not self.deviated:
            x=encode(self,h,b,f,c,hist,public_events,base)
            model=self.parameters()
            m=choose(scores(model,x,menu),model['penalty'])
            self.deviated=m!=base
        self.risk.append(dict(street=len(b),base=base,slot=m,target=menu[m],
                              reason='rollout' if m!=base else 'unchanged'))
        return m,menu[m]

@lru_cache(maxsize=1)
def downside_weights():
    return json.loads(Path('ev-downside.json').read_text())

class Downside(DollyEV):
    """Same architecture, different training objective. Evaluation only."""
    parameters=staticmethod(downside_weights)
