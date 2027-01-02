"""Build a relocatable runtime and collect only the frozen policy dependency closure."""
import hashlib,shutil,sys,subprocess,json
from pathlib import Path
src=Path(sys.base_prefix)
dest=Path('dist/Dolly')
target=dest/'motor'
target.mkdir(parents=True)
for pattern in ('python.exe','python*.dll','vcruntime*.dll','LICENSE.txt'):
    for p in src.glob(pattern):shutil.copy2(p,target/p.name)
shutil.copytree(src/'DLLs',target/'DLLs',ignore=shutil.ignore_patterns('*.pdb','*.lib','_test*','tcl*','tk*','_tkinter*'))
shutil.copytree(src/'Lib',target/'Lib',ignore=shutil.ignore_patterns('__pycache__','site-packages','test','tests','ensurepip','tkinter','idlelib','turtledemo','venv'))
subprocess.run([sys.executable,'-m','pip','install','--no-compile','--target',str(target/'Lib/site-packages'),'numpy==2.4.6','scipy==1.17.1','xgboost==3.0.4','eval7==0.1.10','pyparsing==3.2.3','future==1.0.0'],check=True)
(target/'python311._pth').write_text('Lib\nDLLs\nLib/site-packages\n../scripts\n..\nimport site\n')
def copy(rel):
    p=Path(rel)
    assert p.is_file(),rel
    (dest/p).parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(p,dest/p)
for module in 'supported_policy pressure_policy pressure_features dolly_policy dolly_acpc dolly21 dolly_ev dolly076 dolly075 dolly074 adapter073 dolly073 dolly040 variable040 variable038 multi035 dolly2_math_core d21_range d21_stats calibration acpc_features'.split():
    copy('scripts/'+module+'.py')
for name in ['ev-downside.json','dolly21-robust.json','dolly21-range.json']:copy(name)
for path in ['dolly-pressure/model','dolly-calibration/fit','dolly-acpc/weights-0','dolly-acpc/weights-1','dolly-policy/family/memory','dolly-policy/memory','dolly2-073/policy073','dolly2-074/policy074','dolly2-076/policy076']:
    copy('research/'+path+'.json')
for n in range(2,11):
    copy(f'research/dolly2-040/rules-{n}.json')
    if n>2:copy(f'research/dolly2-035/table-{n}.json')
for path in Path('play').glob('*'):
    if path.is_file():shutil.copyfile(path,dest/path.name)
(dest/'policy.json').write_text(json.dumps(dict(source='eca1db0a8dfef3203b90f0459e8d9e7aa3f3030a',files={p.relative_to(dest).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.rglob('*')) if p.is_file() and target not in p.parents}),indent=2))
