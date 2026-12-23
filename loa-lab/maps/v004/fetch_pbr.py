import json, urllib.request, pathlib, io, time
from PIL import Image
out=pathlib.Path('pbr');out.mkdir(exist_ok=True)
assets={'cobblestone_floor_08':'cobblestone_floor_07','medieval_blocks_03':'medieval_blocks_03','dark_rock':'dark_rock','forest_leaves_02':'forest_leaves_02'}
alias={'diff':('diff','diffuse','albedo','basecolor','basecolour','color'),'rough':('rough','roughness'),'disp':('disp','displacement','height','bump')}
manifest=[]
def get(url):
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'LOA Blender asset lab/1.0 (https://github.com/ProjectGenesisAssets2/genesis-equipment-assets; Poly Haven CC0)'})
            with urllib.request.urlopen(req,timeout=60) as r:return r.read()
        except Exception:
            if attempt==2:raise
            time.sleep(2)
for asset,slug in assets.items():
    data=json.loads(get('https://api.polyhaven.com/files/'+slug))
    print('PBR_API',slug,list(data),flush=True)
    keys={k.casefold().replace('_','').replace(' ',''):k for k in data}
    for key in ('diff','rough','disp'):
        actual=next((keys[a] for a in alias[key] if a in keys),None)
        if actual is None:raise RuntimeError(f'{slug}: missing {key}; API keys={list(data)}')
        choices=data[actual]
        source=None
        for res in ('2k','4k','1k','8k'):
            formats=choices.get(res,{})
            for fmt in ('jpg','png'):
                record=formats.get(fmt)
                if isinstance(record,dict) and record.get('url'):
                    source=record['url'];break
            if source:break
        if not source:raise RuntimeError(f'{slug}/{actual}: no image in {list(choices)}')
        raw=get(source)
        im=Image.open(io.BytesIO(raw)).convert('RGB' if key=='diff' else 'L')
        path=out/(asset+'_'+key+'.jpg');im.save(path,quality=96,subsampling=0)
        manifest.append({'asset':slug,'local_alias':asset,'map':key,'url':source,'license':'CC0','file':str(path)})
        print('PBR_OK',asset,key,im.size,flush=True)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
