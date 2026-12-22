import json,pathlib
P=pathlib.Path
g=json.loads(P('training052.json').read_text())['groups']
rules={}
for pair,row in sorted(g.items()):
    key,name=pair.split('/')
    if row[2]>0 and min(row[5])>0:
        assert key not in rules
        rules[key]=name
assert rules
P('policy052.json').write_text(json.dumps(rules,indent=2))
