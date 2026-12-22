import glob,json,collections
hs=sum([json.load(open(p))['hands'] for k in ['long','confirm'] for p in sorted(glob.glob(k+'044-*/hands.json'))],[])
assert len(hs)==2000
g=collections.defaultdict(list)
for h in hs:
 v=h['winnings_chips'];a=h['action'];s=h['client_pos'];ds=h['decisions']
 g['edits' if h['edits'] else 'no_edits'].append(v)
 g['showdown' if not a.endswith('f') else 'fold'].append(v)
 if s==1:g['open_'+ds[0]['sent']].append(v)
 if abs(v)==20000:
    print(s,v,a,h['edits'],ds[0]['view']['hole_cards'])
    g['full_'+str(s)].append(v)
out={k:[len(x),sum(x)] for k,x in g.items()}
print(out)
json.dump(out,open('inspect044.json','w'),indent=2)
