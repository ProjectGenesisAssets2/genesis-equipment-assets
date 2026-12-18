"""Incremental Deep CFR adapter for the academic, fixed-stack FCPA experiment.

Preserves the upstream counterfactual traversal. Corrects unit conditioning,
provides optional public-card features, safe full-batch row alignment and legal
probability normalization. A solver is trained for a particular table size;
heads-up weights must never be presented as a ten-player trained policy.
"""
import numpy as np
import torch
from open_spiel.python.pytorch import deep_cfr as dc
from dolly2_math_core import tensor_features


class PublicState:
    def __init__(self, state, players, enriched, samples, abstract_cards=False):
        self.raw=state;self.players=players;self.enriched=enriched;self.samples=samples;self.abstract_cards=abstract_cards
    def __getattr__(self,key):return getattr(self.raw,key)
    def child(self,a):return PublicState(self.raw.child(a),self.players,self.enriched,self.samples,self.abstract_cards)
    def information_state_tensor(self,player=None):
        player=self.raw.current_player() if player is None else player
        x=tensor_features(self.raw.information_state_tensor(player),self.players,self.samples)
        if not self.enriched:x[-12:]=0
        if self.abstract_cards:x[self.players:self.players+104]=0
        return x


class PublicGame:
    def __init__(self, game, enriched=True, samples=64,abstract_cards=False):
        self.raw=game;self.enriched=enriched;self.samples=samples;self.abstract_cards=abstract_cards
    def __getattr__(self,key):return getattr(self.raw,key)
    def new_initial_state(self):
        return PublicState(self.raw.new_initial_state(),self.raw.num_players(),self.enriched,self.samples,self.abstract_cards)


def valid_batch(buffer,batch_size):
    """Sample or shuffle actual rows once, preserving all field relationships."""
    if buffer is None or not len(buffer):return None
    if batch_size:
        if len(buffer)<batch_size:return None
        return buffer.sample(batch_size)
    ids=np.random.permutation(len(buffer))
    return type(buffer.experience)(*(a[ids].copy() for a in buffer.experience))


class DollySolver(dc.DeepCFRSolver):
    def __init__(self,game,*,enriched=True,equity_samples=64,payoff_scale=400.,abstract_cards=False,**kwargs):
        self.payoff_scale=float(payoff_scale)
        if not np.isfinite(self.payoff_scale) or self.payoff_scale<=0:raise ValueError('Invalid payoff scale')
        super().__init__(PublicGame(game,enriched,equity_samples,abstract_cards),**kwargs)

    def _traverse_game_tree(self,state,player):
        if state.is_terminal():return state.returns()[player]/self.payoff_scale
        return super()._traverse_game_tree(state,player)

    def _fit(self,buffer,batch_size,net,opt,steps,field):
        result=None
        for _ in range(steps):
            samples=valid_batch(buffer,batch_size)
            if samples is None:return None
            x=torch.as_tensor(samples.info_state,dtype=torch.float32,device=self._device)
            y=torch.as_tensor(getattr(samples,field),dtype=torch.float32,device=self._device)
            t=torch.as_tensor(samples.iteration,dtype=torch.float32,device=self._device)
            opt.zero_grad();pred=net(x)
            if pred.shape!=y.shape:raise ValueError('Prediction/label shape mismatch')
            loss=(t*(pred-y).square()).mean()
            if not torch.isfinite(loss):raise FloatingPointError('Nonfinite regression loss')
            loss.backward();opt.step();result=float(loss.detach())
        return result

    def _learn_advantage_network(self,player):
        return self._fit(self._advantage_memories[player],self._batch_size_advantage,
                         self._advantage_networks[player],self._optimizer_advantages[player],
                         self._advantage_network_train_steps,'advantage')

    def _learn_strategy_network(self):
        return self._fit(self._strategy_memories,self._batch_size_strategy,
                         self._policy_network,self._optimizer_policy,
                         self._policy_network_train_steps,'strategy_action_probs')

    @torch.inference_mode()
    def action_probabilities(self,state,player_id=None):
        if not isinstance(state,PublicState):
            state=PublicState(state,self._num_players,self._game.enriched,self._game.samples,self._game.abstract_cards)
        p=super().action_probabilities(state,player_id)
        mass=sum(float(v) for v in p.values())
        if mass<=0 or not np.isfinite(mass):raise FloatingPointError('Invalid legal probability mass')
        return {a:float(v)/mass for a,v in p.items()}
