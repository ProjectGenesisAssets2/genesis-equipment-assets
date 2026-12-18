"""Bridge four-action Dolly inference to the full integer-raise engine.

The opponent's raises are not rounded or restricted. Dolly retains its own
four-action menu. Histories beyond the trained size fail explicitly.
"""
import numpy as np
import torch
from dolly2_math_core import tensor_features


def menu(state):
    fold,call,low,high=state._legal()
    c=state._contributions;p=state.current_player()
    pot_raise=sum(c)+2*max(c)-c[p]
    result={}
    if fold:result[0]=0
    if call:result[1]=1
    if low is not None:
        if low<=pot_raise<=high:result[2]=pot_raise
        if pot_raise!=high:result[3]=high
    return result


def compact_tensor(state,max_length=23):
    raw=np.asarray(state.raw.information_state_tensor(),dtype=np.float32)
    full_length=(len(raw)-106)//3
    assert len(raw)==106+3*full_length
    length=len(state.raw.history())
    if length>max_length:
        raise ValueError(f'History length {length} exceeds trained capacity {max_length}; no silent truncation')
    bits=raw[106:106+2*full_length].reshape(-1,2)[:length].copy()
    amounts=raw[106+2*full_length:][:length].copy()
    totals=[state.spec.big_blind,state.spec.small_blind];ei=0
    for i in range(length):
        if bits[i].sum()==0:continue # Nonterminal HU: these are card deals.
        event=state.history[ei];ei+=1;p=event['player']
        target=sum(totals)+2*max(totals)-totals[p]
        totals[p]+=event['paid']
        if event['kind']=='raise_to' and event['all_in'] and totals[p]!=target:
            bits[i]=[1,1]
    assert ei==len(state.history)
    x=np.zeros(106+3*max_length,dtype=np.float32);x[:106]=raw[:106]
    x[106:106+2*length]=bits.ravel()
    x[106+2*max_length:106+2*max_length+length]=amounts
    return x


@torch.inference_mode()
def probabilities(solver,state):
    length=(solver._embedding_size-12-106)//3
    x=tensor_features(compact_tensor(state,length),2,solver._game.samples)
    if not solver._game.enriched:x[-12:]=0
    if solver._game.abstract_cards:x[2:106]=0
    p=solver._policy_network(torch.tensor(x)[None])[0].numpy().astype(float)
    legal=menu(state);z=sum(p[a] for a in legal)
    if z<=0 or not np.isfinite(z):raise ValueError('Invalid probability mass')
    return {a:float(p[a]/z) for a in legal}


def action_for_slot(state,slot):
    from poker_lab.game import Action
    raw=menu(state)[slot]
    if raw==0:return Action('fold')
    if raw==1:return Action('call')
    return Action('raise_to',raw-state._street_start[state.current_player()])
