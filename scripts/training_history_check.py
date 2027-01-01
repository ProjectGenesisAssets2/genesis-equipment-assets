"""Check the registered sources and compare aggregate CSV to session-level records."""
import hashlib, csv, io, json, os, subprocess, zipfile
from pathlib import Path
from statistics import fmean
from math import isclose
from scipy.stats import sem, t
folder=Path('research/dolly-training')
meta=json.loads((folder/'sources.json').read_text())
def gh(endpoint):
    return subprocess.check_output(['gh','api',f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/{endpoint}"],timeout=40)
r=json.loads(gh('runs/'+str(meta['run'])))
assert r['head_sha']==meta['commit'] and r['head_branch']==meta['branch'] and r['conclusion']=='success'
assert len(meta['files'])==9
raw=[]
for x in meta['files']:
    content=gh(f"artifacts/{x['id']}/zip")
    assert hashlib.sha256(content).hexdigest()==x['sha256']
    n=x['seats']
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        assert sorted(z.namelist())==[f'blocks-{n}.csv',f'prior-{n}.json']
        for name in z.namelist():
            assert z.read(name)==(folder/name).read_bytes()
        raw+=list(csv.DictReader(io.StringIO(z.read(f'blocks-{n}.csv').decode())))
assert len(raw)==432
res=list(csv.DictReader((folder/'results.csv').open()))
assert len(res)==54
for r in res:
    selected=[x for x in raw if x['seats']==r['seats'] and x['regime']==r['regime'] and r['part'] in (x['half'],'whole')]
    d=[]
    for i in range(12):
        s=[x for x in selected if int(x['block'])==i]
        d.append(sum(float(x['loss_history'])-float(x['loss_fixed']) for x in s) / sum(int(x['public_actions']) for x in s))
    vals=[fmean(d),*t.interval(.95,len(d)-1,loc=fmean(d),scale=sem(d))]
    assert all(isclose(float(r[k]),v,abs_tol=1e-10) for k,v in zip(('delta','low95','high95'),vals))
    for a,b in [('decisions','paired'),('changed','different_hands'),('compared','exposed'),('hands','hands'),('public_actions','public_actions')]:
        assert sum(int(x[b]) for x in selected)==int(r[a])
print('Passed hash and recomputation checks for all 54 contrasts including both halves.')
