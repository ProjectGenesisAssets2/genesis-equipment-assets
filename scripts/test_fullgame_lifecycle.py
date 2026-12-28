"""Regression for all diagnostic arms: start, decide, finish, restart."""
from final_fullgame_adapter import Candidate
from poker_lab.game import HoldemState,GameSpec,Action
spec=GameSpec(stack=400,small_blind=1,big_blind=2)
for version in ('final','frozen','076'):
    a=Candidate(version,'lifecycle')
    for i in range(12):
        p=i%2;s=HoldemState.new(20261228+i,spec)
        a.start(p,spec)
        assert a.bot.seat==p and hasattr(a.bot,'change')
        while not s.is_terminal():
            if s.current_player()==p:s.apply_action(a.act(s))
            else:s.apply_action(Action('call'))
        net=s.returns();assert abs(sum(net))<1e-6
        a.finish(net[p],events=s.history)
        assert a.bot.seat is None and a.bot.count==i+1
    print('LIFECYCLE_OK',version,12,flush=True)
