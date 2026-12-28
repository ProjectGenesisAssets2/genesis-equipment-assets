from dolly_context import texture,range_estimate,raise_proxy,fold_lower,likelihood
from dolly2_math_core import CARD_NAMES
def ids(s):return tuple(CARD_NAMES.index(x) for x in s.split())
h=ids('8s 5d');flop=ids('Js 7s 5c');turn=flop+ids('4h');river=turn+ids('5s')
t=texture(h,flop);assert t['category']==1 and t['low_pair'],t
t=texture(h,river,turn);assert t['category']==3 and t['new_threat'] and t['flush'] and t['danger'],t
h2=ids('As Ks');b2=ids('Qs Js Ts 4d 5c')
assert texture(h2,b2)['category']==8
assert fold_lower([1]*11)==0 and fold_lower([1]*30)>.7 and fold_lower([0]*30)==0
assert raise_proxy(100,10,100,.3,.2,0)<0
assert raise_proxy(100,10,50,.3,.2,.9)>0
e=[(1,3,2,12,16,12),(1,4,2,24,40,24),(1,5,2,48,88,48)]
boards={3:flop,4:turn,5:river}
a=range_estimate(h,river,[1],boards,e,64)
assert a==range_estimate(h,river,[1],boards,e,64) and all(0<=v<=1 for v in a)
assert likelihood(ids('As Ks'),boards,e,1)>likelihood(ids('2d 3c'),boards,e,1)
print('CONTEXT_UNIT',a,'passed')
