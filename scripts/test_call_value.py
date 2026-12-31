"""An intervention can only stop a hand at a legal priced call."""
from ev_host import layout, n, shard, run, fullgame
from dolly_call import CallValue, RecordCalls, Downside, estimates
assert len(estimates()['heads']) == 3
for h in range(12):
    stacks, ids, _ = layout(25*h, 80000+shard)
    game = fullgame(stacks)
    def replay(kind):
        agent = kind(n,'test')
        result = run(3200000000+shard*100+h,agent,stacks,game,ids,'unseen')
        return result, agent.risk
    old, hist = replay(Downside)
    assert (old,hist) == replay(RecordCalls)
    new, events = replay(CallValue)
    assert (new,events) == replay(CallValue)
    if events!=hist:
        assert events[-1]['reason']=='call_value' and events[-1]['slot']==0
        assert events[-1]['upper']<0
        assert events[:-1]==hist[:len(events)-1] and hist[len(events)-1]['slot']==1
        assert new['bb'] <= 0 and new['deck']==old['deck']
    else:
        assert old==new
print('CALL_VALUE_PASS',n)
