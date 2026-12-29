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
