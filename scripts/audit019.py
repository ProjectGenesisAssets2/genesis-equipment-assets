import csv,statistics,json,math,pathlib,sys
root=pathlib.Path(sys.argv[1])
data=json.loads((root/'summary.json').read_text())
rows=list(csv.DictReader((root/'hands.csv').open()))
assert len(rows)==20000 and len(set(r['deck_seed'] for r in rows))==10000
for i,r in enumerate(rows):
    assert (int(r['pair']),int(r['seat']))==divmod(i,2)
    assert r['deck_seed']==rows[i^1]['deck_seed']
v=[float(r['net_bb']) for r in rows]
g=sum(max(x,0) for x in v)
l=sum(max(-x,0) for x in v)
assert g-l==data['net_bb'] and g==data['gross_gains_bb'] and l==data['gross_losses_bb']
for k,c in [('bb100_ci95',1),('margin_ci95_bb100',1.3)]:
    a=[max(x,0)-c*max(-x,0) for x in v]
    pairs=[(x+y)*50 for x,y in zip(a[::2],a[1::2])]
    mu=statistics.mean(pairs)
    e=1.96*statistics.stdev(pairs)/100
    assert all(math.isclose(x,y) for x,y in zip([mu-e,mu+e],data[k]))
print(data)
