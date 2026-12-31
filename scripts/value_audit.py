"""Historical accounting only. No card inference or counterfactual returns."""
import csv, io, json, re, zipfile, statistics, math
from collections import Counter, defaultdict

def classify(row):
    seat = int(row['seat'])
    net = float(row['net_bb'])
    paid = [100, 50]
    jam = None
    last = 'showdown'
    hero_folds = False
    first = None
    stats = Counter()
    for street, line in enumerate(row['action'].split('/')):
        actor = int(street == 0)
        start = max(paid) if street else 0
        pieces = re.findall(r'b\d+|[kcf]', line)
        assert ''.join(pieces) == line
        for token in pieces:
            cost = max(paid) - paid[actor]
            pot = sum(paid) + cost
            if actor == seat:
                if first is None:
                    first = token
                stats[f'{street}/{token[0]}'] += 1
                if cost and street:
                    stats[f'face{street}'] += 1
                if token == 'f':
                    hero_folds = True
            if token.startswith('b'):
                target = start + int(token[1:])
                assert max(paid) < target <= 20000
                if actor == seat and target == 20000:
                    jam = (street, (target - max(paid)) / pot, paid[seat]/100)
                paid[actor] = target
            elif token == 'f':
                assert net == paid[actor]/100 * (-1 if actor == seat else 1)
                last = 'hero fold' if hero_folds else 'rival fold'
            elif token == 'c':
                paid[actor] += cost
            actor = 1 - actor
    if last == 'showdown':
        assert paid[0] == paid[1] and abs(net) in (0, paid[0]/100)
    if jam:
        group = 'jam>pot' if jam[1] > 1 else 'jam<=pot'
    elif abs(net) == 200:
        group = 'called stack'
    else:
        group = last
    return group, last, jam, stats, first

def audit(label):
    with zipfile.ZipFile(label + '.zip') as z:
        rows = list(csv.DictReader(io.TextIOWrapper(z.open(next(n for n in z.namelist() if n.endswith('csv'))))))
    button = defaultdict(float)
    limps = defaultdict(float)
    groups = defaultdict(list)
    counts = Counter()
    for r in rows:
        group, last, jam, stats, first = classify(r)
        v = float(r['net_bb'])
        counts.update(stats)
        groups[group].append(v)
        groups['seat'+r['seat']].append(v)
        if jam:
            groups[group+' '+last].append(v)
            groups['jam street '+str(jam[0])].append(v)
            groups['jam over 10 pots' if jam[1] > 10 else 'jam up to 10 pots'].append(v)
            groups['jam increment over fold'].append(v+jam[2])
        if r['seat']=='1':
            groups['button '+first].append(v)
            button[r['session']] += v + .5
            limps[r['session']] += (v + .5) if first == 'c' else 0.
    estimates = {}
    for key, values in [('button_minus_always_fold', button), ('limps_minus_fold', limps)]:
        z = list(values.values())
        half = 1.985 * statistics.stdev(z) / math.sqrt(len(z))
        estimates[key] = [statistics.mean(z), statistics.mean(z)-half, statistics.mean(z)+half]
    return dict(relative_to_fold_bb_per_session=estimates, hands=len(rows), actions=dict(counts), stats={g:[len(v),sum(v),round(100*sum(v)/len(rows),3)] for g,v in sorted(groups.items())})
if __name__ == '__main__':
    print(json.dumps({f:audit(f) for f in ('base','ev','down')},indent=2))
