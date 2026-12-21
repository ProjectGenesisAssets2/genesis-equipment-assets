from server import Practice,random
import json
out={}
for n in range(2,11):
    t=Practice(n,random.Random(37000+n))
    turns=actions=show=0
    for i in range(100):
        if i:t.start()
        while True:
            d=t.public()
            assert len(d['seats'][0]['cards'])==2
            if d['end']:break
            assert all(not x['cards'] for x in d['seats'][1:])
            assert 1 in d['legal']
            t.act(1 if i%3==0 else t.rng.choice(list(d['legal'])))
            turns+=1
        assert sum(x['net'] for x in d['seats'])==0
        assert all(not x['cards'] for x in d['seats'][1:] if x['fold'])
        actions+=len(d['log'])
        show+=any(bool(x['cards']) for x in d['seats'][1:])
    out[n]=dict(hands=100,turns=turns,bot=actions-turns,show=show)
print(out)
open('mesa.json','w').write(json.dumps(out))
