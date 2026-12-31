"""Each confidence interval clusters paired outcomes by reset block."""
import os
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from ev_report import interval

ARMS=('d21','blind','plain','downside','value','ev','final','076')
ROBUST=os.environ.get('D21_ROBUST','0')=='1'
if ROBUST:ARMS=('robust','d21','downside')
contrast=ARMS[0]+'_minus_arm'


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
                        assert r['regime'] == ('stable', 'changing', 'unseen', 'pressure')[batch//9]
                    if index == 0 and p == 0:
                        digest = r['deck']
                        assert digest not in decks
                        decks.add(digest)
                        seat = r['seat']
                    assert r['deck'] == digest and (seats == 2 or r['seat'] == seat)
                    yield dict(arm=arm, block=int(r['block']), seat=int(r['seat']),
                               opening=r.get('opening'), bb=float(r['bb']),
                               integer_bb=float(r['integer_bb']),
                               **{k: int(r[k]) for k in ('loss_stack','jam','changes','decisions','line','intervene','before','after','street')})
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
        result[a]['corrections']=sum(r['intervene'] for r in rows)
        result[a]['switches']=dict(Counter(f"{r['street']}/{r['before']}/{r['after']}" for r in rows if r['intervene']))
        result[a]['facing3']=dict(Counter(r['line'] for r in rows if r['line']>=0))
        result[a]['called3net']=sum(r['bb'] for r in rows if r['line']==1)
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
panels = [list(read('panel', i, (4400000000 if ROBUST else 4200000000)+10000*i, 3000, 1, 250)) for i in range(36)]
for i, cell in enumerate(panels):
    results[str(i)] = summarize([cell])
results['primary'] = summarize(panels[:18])
for j, regime in enumerate(('stable','changing','unseen','pressure')):
    results[regime] = summarize(panels[j*9:j*9+9])
for name, start in [('holdem',4240000000), ('duel',4250000000)]:
    if ROBUST:start+=20000000 if name=='holdem' else 15000000
    rows = [r for i in range(10) for r in read(name,i,start+i*500,500,2,100)]
    results[name] = summarize([rows])
assert len(decks) == 118000 and len(fingerprints) == 56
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
