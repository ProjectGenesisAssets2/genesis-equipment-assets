import json, urllib.request, pathlib, io, time
from PIL import Image
out=pathlib.Path('pbr');out.mkdir(exist_ok=True)
assets=['cobblestone_floor_08','medieval_blocks_03','dark_rock','forest_leaves_02']
manifest=[]
def get(url):
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'LOA Blender asset lab (Poly Haven CC0)'})
            with urllib.request.urlopen(req,timeout=60) as r:return r.read()
        except Exception:
            if attempt==2:raise
            time.sleep(2)
for asset in assets:
    data=json.loads(get('https://api.polyhaven.com/files/'+asset))
    for key in ['diff','rough','disp']:
        formats=data[key]['2k']
        fmt=next((f for f in ['jpg','png'] if f in formats),None)
        if fmt is None:raise RuntimeError((asset,key,list(formats)))
        source=formats[fmt]['url'];raw=get(source)
        im=Image.open(io.BytesIO(raw)).convert('RGB' if key=='diff' else 'L')
        path=out/(asset+'_'+key+'.jpg');im.save(path,quality=96,subsampling=0)
        manifest.append({'asset':asset,'map':key,'url':source,'license':'CC0','file':str(path)})
        print('PBR_OK',asset,key,im.size,flush=True)
(out/'manifest.json').write_text(json.dumps(manifest,indent=2))
