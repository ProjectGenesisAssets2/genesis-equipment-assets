"""Use frozen transport and lifecycle with the same EV policy as in multiway."""
from final_fullgame_adapter import Candidate
from dolly_ev import DollyEV,Downside

def make(version,name):
    if version not in ('ev','original','downside'):
        return Candidate(version,name)
    adapter=Candidate('final',name)
    adapter.bot=(Downside if version=='downside' else DollyEV)(2,name)
    return adapter
