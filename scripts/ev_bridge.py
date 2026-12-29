"""Use frozen transport and lifecycle with the same EV policy as in multiway."""
from final_fullgame_adapter import Candidate
from dolly_ev import DollyEV

def make(version,name):
    if version!='ev':
        return Candidate(version,name)
    adapter=Candidate('final',name)
    adapter.bot=DollyEV(2,name)
    return adapter
