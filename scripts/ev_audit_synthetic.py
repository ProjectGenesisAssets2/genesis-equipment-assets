"""Rebuild the original contextual aggregate from the 18 unmodified artifacts."""
import json,math,statistics as st,zipfile
from pathlib import Path
def rebuild():
    rows=[]
    for j in range(18):
        panel=json.loads(zipfile.ZipFile(f'context-multi-{j}.zip').read('context-multi.json'))
        p=panel['summary']
        assert p['seats']==2+j%9 and p['regime']==('stable' if j<9 else 'changing')
        assert len(panel['rows'])==1000
        for h,r in enumerate(panel['rows']):
            assert r[0]==(61000000 if j<9 else 141000000)+2000*j+h
            rows.append(r)
    assert len({r[0] for r in rows})==18000
    out={}
    for k,name in enumerate(['context','final','076'],1):
        vals=[r[k] for r in rows]
        out[name]=dict(bb100=100*st.mean(vals),net=sum(vals),large=sum(x<=-30 for x in vals),
                       won=sum(x for x in vals if x>0),lost=-sum(x for x in vals if x<0),
                       slot3=sum(r[k+3] for r in rows))
    for length in (100,250,1000):
        blocks=[100*st.mean(r[1]-r[2] for r in rows[i:i+length]) for i in range(0,len(rows),length)]
        out[str(length)]=dict(context_minus_final=st.mean(blocks),se=st.stdev(blocks)/math.sqrt(len(blocks)))
    return out
if __name__=='__main__':print(json.dumps(rebuild(),indent=2))
