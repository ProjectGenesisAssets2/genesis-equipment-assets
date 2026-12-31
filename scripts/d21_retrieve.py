"""Read only the declared artifacts of frozen runs in this repository."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile
import subprocess, os, hashlib, json, re, time

repo='ProjectGenesisAssets2/genesis-equipment-assets'
assert os.environ['GITHUB_REPOSITORY'].lower()==repo.lower()
root=Path('research/dolly21')
sources=json.loads((root/'runs.json').read_text())
artifacts={}


def api(resource):
    return subprocess.check_output(['gh','api','repos/'+repo+'/actions/'+resource],timeout=90)


def obtain(item):
    name,entry=item
    for attempt in range(3):
        try:
            data=api('artifacts/'+str(entry['id'])+'/zip')
            assert hashlib.sha256(data).hexdigest()==entry['sha256']
            Path(name).write_bytes(data)
            return
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
            if attempt==2:raise


deadline=time.monotonic()+420
for s in sources.values():
    base='runs/'+str(s['run'])
    run=json.loads(api(base))
    while run['status']!='completed' and time.monotonic()<deadline:
        time.sleep(20)
        run=json.loads(api(base))
    assert run['head_branch']=='research-dolly-21-20261231'
    assert run['conclusion']=='success' and run['head_sha']==s['commit']
    result=json.loads(api(base+'/artifacts?per_page=100'))
    assert len(result['artifacts'])==result['total_count']==s['count']
    for art in result['artifacts']:
        assert not art['expired'] and re.fullmatch('[a-z0-9-]+',art['name'])
        name=s['prefix']+art['name']+'.zip'
        assert name not in artifacts
        artifacts[name]=dict(id=art['id'],run=s['run'],sha256=art['digest'].removeprefix('sha256:'))
with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(obtain,artifacts.items()))
for fit in ('res-d21-fit.zip','res-d21-robust.zip'):
    with ZipFile(fit) as z:
        for path in z.namelist():
            if path.startswith('dolly21'):
                assert z.read(path)==Path(path).read_bytes()
for prefix in ['d21-','rb-']:
    replay=json.loads(ZipFile(prefix+'replay.zip').read('shadow.json'))
    assert replay['verified']==9900 and replay['decisions']==30397
    assert sum(replay['observed_limp_call'].values())==1537
Path('artifacts.json').write_text(json.dumps(artifacts,indent=2,sort_keys=True))
print('Verified',len(artifacts),'ZIP archives')