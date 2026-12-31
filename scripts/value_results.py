"""Each confidence interval clusters paired outcomes by reset block."""
import os
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from ev_report import interval

TRIAL = int(os.environ.get('VALUE_TRIAL', '1'))
assert TRIAL in (1, 2)
pair = ('value', 'single') if TRIAL == 1 else ('risk', 'value')
ARMS = (*pair, 'downside', 'ev', 'final', '076')
contrast = ARMS[0] + '_minus_arm'


def read(name, batch, start, deals, seats, block_size):
    path = Path(f'{name}-{batch}.csv')
    fingerprints[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    with path.open() as src:
        rows = csv.DictReader(src)
        for j in range(deals):
            for p in range(seats):
                for index, arm in enumerate(ARMS):
                    r = next(rows)
                    assert r['arm'] == arm and int(r['deal']) == start+j
                    if seats == 2:
                        assert int(r['seat']) == p
                        assert int(r['block']) == 5*batch + j//block_size
                    else:
                        assert int(r['block']) == j//block_size and int(r['n']) == 2+batch%9
                        assert r['regime'] == ('stable', 'changing', 'unseen')[batch//9]
                    if index == 0 and p == 0:
                        digest = r['deck']
                        assert digest not in decks
                        decks.add(digest)
                        seat = r['seat']
                    assert r['deck'] == digest and (seats == 2 or r['seat'] == seat)
                    yield dict(arm=arm, block=int(r['block']), seat=int(r['seat']),
                               opening=r.get('opening'), bb=float(r['bb']),
                               integer_bb=float(r['integer_bb']),
                               **{k: int(r[k]) for k in ('loss_stack','jam','changes','decisions')})
        assert next(rows, None) is None


def summarize(cells):
    groups = {a: [] for a in ARMS}
    metrics = {a: [] for a in ARMS}
    for cell in cells:
        blocks = defaultdict(list)
        for r in cell:
            groups[r['arm']].append(r)
            blocks[r['arm'], r['block']].append(r)
        for arm in ARMS:
            splits = [rows for (a, _), rows in blocks.items() if a == arm]
            assert len(splits) in (12, 50)
            metrics[arm].append([[100*mean(r[k] for r in block) for block in splits]
                                 for k in ('bb', 'loss_stack')])
    result = {}
    for a, rows in groups.items():
        bb = [r['bb'] for r in rows]
        result[a] = dict(hands=len(bb), net=sum(bb), gross_won=sum(v for v in bb if v>0),
            gross_lost=-sum(v for v in bb if v<0), large=sum(v<=-30 for v in bb),
            stacks=sum(r['loss_stack'] for r in rows), jams=sum(r['jam'] for r in rows),
            changes=sum(r['changes'] for r in rows), decisions=sum(r['decisions'] for r in rows),
            integer_bb100=100*mean(r['integer_bb'] for r in rows),
            bb100=interval([z[0] for z in metrics[a]]))
        if rows[0]['opening'] is not None:
            result[a]['opens'] = dict(Counter(r['opening'] for r in rows if r['seat']==1))
            result[a]['seat_bb100'] = [100*mean(r['bb'] for r in rows if r['seat']==p) for p in (0,1)]
        for index, key in enumerate((contrast, 'stack_delta100')):
            diff = [[x-y for x,y in zip(new[index], old[index], strict=True)]
                    for new, old in zip(metrics[ARMS[0]], metrics[a], strict=True)]
            result[a][key] = interval(diff)
    return result


fingerprints = {}
decks = set()
results = {}
panels = [list(read('panel', i, (2300000000 if TRIAL == 1 else 2400000000)+10000*i, 3000, 1, 250)) for i in range(27)]
for i, cell in enumerate(panels):
    results[str(i)] = summarize([cell])
results['primary'] = summarize(panels[:18])
for j, regime in enumerate(('stable','changing','unseen')):
    results[regime] = summarize(panels[j*9:j*9+9])
for name, start in [('holdem',351000000), ('duel',362000000)]:
    if TRIAL == 2:
        start += 30000000
    rows = [r for i in range(10) for r in read(name,i,start+i*500,500,2,100)]
    results[name] = summarize([rows])
assert len(decks) == 91000 and len(fingerprints) == 47
Path('results.json').write_text(json.dumps(results, indent=2, allow_nan=False))
Path('sha.json').write_text(json.dumps(fingerprints, indent=2))
with open('results.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['panel','arm','hands','bb100','low','high','delta','lo','hi','net',
                     'gross_won','gross_lost','large','stacks','jams','changes','decisions'])
    for cell, arms in results.items():
        for arm, r in arms.items():
            writer.writerow([cell, arm, r['hands'], *r['bb100'], *r[contrast],
                             *[r[k] for k in ('net','gross_won','gross_lost','large','stacks',
                                              'jams','changes','decisions')]])
