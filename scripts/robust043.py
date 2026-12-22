from pathlib import Path
import numpy as np,json
a=np.array(json.loads(Path('result043/all.json').read_text()))
out={}
for tag in range(6):
 x=a if tag==5 else np.array([b[b[:,1]==tag] for b in a])
 v=x[:,:,2:6]
 dif=v[:,:,1:3]-v[:,:,0:1]
 z=dif.sum(1)
 out[tag]=dict(ahead=(z>0).sum(0).tolist(),behind=(z<0).sum(0).tolist(),
    median=np.median(z,axis=0).tolist(),busts=(v==-200).sum((0,1)).tolist(),
    delta_without_largest_block=(z.sum(0)-z.max(0)).tolist(),
    different=(dif!=0).sum((0,1)).tolist())
 print(tag,out[tag])
Path('robust043.json').write_text(json.dumps(out,indent=2))
