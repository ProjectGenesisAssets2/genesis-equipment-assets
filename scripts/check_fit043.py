import json,math
from pathlib import Path
weights=json.load(open('model043/policy.json'))
report=json.load(open('model043/training.json'))
assert report['fit']>0 and report['selection']>0
assert len(weights['w'])==32 and all(math.isfinite(x) for x in weights['w'])
assert {k:n for k,(n,m,se) in report['groups'].items() if n>=60 and m>.01 and m>2*se}==weights['rules']
print('calibration,selection,mse',report['fit'],report['selection'],report['mse'])
for k,n in weights['rules'].items():print(k,n,report['groups'][k][1:])
