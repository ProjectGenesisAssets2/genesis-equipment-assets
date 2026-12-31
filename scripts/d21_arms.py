"""Frozen evaluation arms. Only Dolly21 is a candidate."""
import os
from dolly21 import Dolly21,Robust21
from dolly_ev import Downside, DollyEV, Dolly076
from dolly_final import DollyFinal
from dolly_value import Value


class Blind(Dolly21):
    variant='-blind'


class Plain(Dolly21):
    variant='-plain'


ARMS={'d21':Dolly21,'blind':Blind,'plain':Plain,'downside':Downside,
      'value':Value,'ev':DollyEV,'final':DollyFinal,'076':Dolly076}

ROBUST=os.environ.get('D21_ROBUST','0')=='1'
if ROBUST:
    ARMS={'robust':Robust21,'d21':Dolly21,'downside':Downside}


def extra(a,events,seat,n):
    response=-1
    if n==2 and seat==1 and len(events)>=3:
        first,second,third=events[:3]
        if first[2]==1 and second[1]==0 and second[2]>=2 and second[5]==4:
            assert third[0]==1 and third[1]==0
            response=third[2]
    change=next((v for v in getattr(a,'risk',()) if v['reason']=='dolly21'),None)
    return dict(line=response,intervene=int(bool(change)),before=change['proposal'] if change else -1,
                after=change['slot'] if change else -1,street=change['street'] if change else -1)
