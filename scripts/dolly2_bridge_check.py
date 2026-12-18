import json
import pathlib
import numpy as np
import pyspiel
from poker_lab.game import HoldemState,GameSpec,Action
from dolly2_fullgame_bridge import menu,compact_tensor,action_for_slot

spec=GameSpec(stack=400,small_blind=1,big_blind=2)
g=pyspiel.load_game('universal_poker',dict(numPlayers=2,betting='nolimit',stack='400 400',blind='2 1',
    numRounds=4,firstPlayer='2 1 1 1',numSuits=4,numRanks=13,numHoleCards=2,numBoardCards='0 3 1 1',bettingAbstraction='fcpa'))
rng=np.random.default_rng(938006);checks=0;max_length=0
for seed in range(512):
    full=HoldemState.new(938006+seed,spec);small=g.new_initial_state();dealt=0
    while not small.is_terminal():
        if small.is_chance_node():
            small.apply_action(full.deck[dealt]);dealt+=1
        else:
            assert not full.is_terminal() and small.current_player()==full.current_player()
            np.testing.assert_array_equal(compact_tensor(full),small.information_state_tensor())
            assert set(menu(full))==set(small.legal_actions())
            slot=int(rng.choice(small.legal_actions()));checks+=1
            small.apply_action(slot);full.apply_action(action_for_slot(full,slot))
            max_length=max(max_length,len(full.raw.history()))
    assert full.is_terminal()
    np.testing.assert_allclose(full.returns(),small.returns(),atol=1e-9)
# Exercise actual off-abstraction raises. Keep histories short; verify exact
# amounts survive and that the full engine accepts every translated own action.
arbitrary=0
for seed in range(64):
    s=HoldemState.new(939006+seed,spec)
    for i in range(4):
        if s.is_terminal():break
        lo,hi=s._legal()[2:]
        if lo is None:s.apply_action(Action('call'));continue
        amount=int(rng.integers(lo,hi+1));s.apply_action(Action('raise_to',amount-s._street_start[s.current_player()]))
        if not s.is_terminal():
            x=compact_tensor(s)
            assert amount in x[152:] # Historical total raise amount, unrounded.
            for slot in menu(s):
                clone=s.clone();clone.apply_action(action_for_slot(clone,slot))
            arbitrary+=1
out=pathlib.Path('evidence');out.mkdir(exist_ok=True)
report=dict(paired_engine_hands=512,identical_decision_tensors=checks,max_history=max_length,
            arbitrary_raise_states=arbitrary,opponent_bet_rounding=False,
            limitation='Bridge validation only. Histories longer than 23 fail explicitly; no P02 strength test here.')
(out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
print('BRIDGE_RESULT '+json.dumps(report),flush=True)
